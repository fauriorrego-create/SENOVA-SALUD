"""Reproducible downloader and schema validator for official CDC NHANES 2021–2023 (.xpt) files.

Downloads public-domain CDC/NCHS SAS Transport files into `machine_learning/datasets/nhanes_2021_2023/`
(excluded from Git via `.gitignore`), computes SHA-256 checksums, validates required columns,
joins strictly on `SEQN`, and prints an exploratory audit summary.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
import sys
import urllib.request

import pandas as pd

NHANES_CYCLE = "2021-2023"
NHANES_BASE_URL = "https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/2021/DataFiles"
NHANES_FILES = {
    "DEMO_L.xpt": ("SEQN", "RIDAGEYR", "RIAGENDR", "WTMEC2YR", "SDMVSTRA", "SDMVPSU"),
    "GHB_L.xpt": ("SEQN", "LBXGH", "WTPH2YR"),
    "TCHOL_L.xpt": ("SEQN", "LBXTC"),
    "TRIGLY_L.xpt": ("SEQN", "LBXTLG", "WTSAF2YR"),
    "BIOPRO_L.xpt": ("SEQN", "LBXSCR"),
    "FASTQX_L.xpt": ("SEQN", "PHAFSTHR"),
    "GLU_L.xpt": ("SEQN", "LBXGLU"),
}

DEFAULT_DATASET_DIR = Path(__file__).resolve().parents[1] / "datasets" / "nhanes_2021_2023"


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def download_nhanes_files(
    target_dir: Path = DEFAULT_DATASET_DIR,
    force: bool = False,
) -> dict[str, dict[str, object]]:
    """Download official CDC NHANES 2021–2023 XPT files reproducibly with SHA-256 verification."""

    target_dir.mkdir(parents=True, exist_ok=True)
    metadata: dict[str, dict[str, object]] = {}

    for filename, expected_cols in NHANES_FILES.items():
        url = f"{NHANES_BASE_URL}/{filename}"
        dest = target_dir / filename
        if force or not dest.is_file() or dest.stat().st_size == 0:
            req = urllib.request.Request(
                url,
                headers={"User-Agent": "Sanova-Academic-Research/1.0 (CDC NHANES public data)"},
            )
            with urllib.request.urlopen(req, timeout=60) as resp:
                if resp.status != 200:
                    raise RuntimeError(f"Error HTTP {resp.status} descargando {url}")
                dest.write_bytes(resp.read())

        df = pd.read_sas(dest, format="xport")
        missing = [c for c in expected_cols if c not in df.columns]
        if missing:
            raise ValueError(f"Archivo {filename} sin columnas esperadas: {missing}. Disponibles: {list(df.columns)[:20]}")
        if df["SEQN"].duplicated().any():
            raise ValueError(f"Se detectaron SEQN duplicados en {filename}.")

        metadata[filename] = {
            "url": url,
            "size_bytes": dest.stat().st_size,
            "sha256": sha256_file(dest),
            "rows": int(len(df)),
            "columns_verified": list(expected_cols),
            "all_columns_count": int(len(df.columns)),
        }

    manifest_path = target_dir / "nhanes_2021_2023_sources.json"
    manifest_path.write_text(json.dumps(metadata, indent=2, ensure_ascii=False), encoding="utf-8")
    return metadata


def load_and_audit_nhanes_cohort(dataset_dir: Path = DEFAULT_DATASET_DIR) -> tuple[pd.DataFrame, dict[str, object]]:
    """Merge CDC NHANES 2021–2023 files by SEQN and inspect cohort filters, fasting, and top-coding."""

    demo = pd.read_sas(dataset_dir / "DEMO_L.xpt", format="xport")
    ghb = pd.read_sas(dataset_dir / "GHB_L.xpt", format="xport")
    tchol = pd.read_sas(dataset_dir / "TCHOL_L.xpt", format="xport")
    trigly = pd.read_sas(dataset_dir / "TRIGLY_L.xpt", format="xport")
    biopro = pd.read_sas(dataset_dir / "BIOPRO_L.xpt", format="xport")
    fastqx = pd.read_sas(dataset_dir / "FASTQX_L.xpt", format="xport")
    glu = pd.read_sas(dataset_dir / "GLU_L.xpt", format="xport")

    demo_cols = [c for c in ("SEQN", "RIDAGEYR", "RIAGENDR", "RIDEXPRG", "WTMEC2YR", "SDMVSTRA", "SDMVPSU") if c in demo.columns]
    merged = demo[demo_cols].merge(ghb[["SEQN", "LBXGH", "WTPH2YR"]], on="SEQN", how="left")
    merged = merged.merge(tchol[["SEQN", "LBXTC"]], on="SEQN", how="left")
    merged = merged.merge(trigly[["SEQN", "LBXTLG", "WTSAF2YR"]], on="SEQN", how="left")
    biopro_cols = [c for c in ("SEQN", "LBXSCR", "LBXSTR") if c in biopro.columns]
    merged = merged.merge(biopro[biopro_cols], on="SEQN", how="left")
    merged = merged.merge(fastqx[["SEQN", "PHAFSTHR"]], on="SEQN", how="left")
    merged = merged.merge(glu[["SEQN", "LBXGLU"]], on="SEQN", how="left")

    assert not merged["SEQN"].duplicated().any(), "SEQN duplicados tras la unión."

    adults = merged[merged["RIDAGEYR"] >= 18].copy()
    # Exclude pregnant participants when pregnancy indicator is present (RIDEXPRG == 1)
    if "RIDEXPRG" in adults.columns:
        pregnant_count = int((adults["RIDEXPRG"] == 1).sum())
        adults = adults[adults["RIDEXPRG"] != 1].copy()
    else:
        pregnant_count = 0

    adults_with_hba1c = adults.dropna(subset=["LBXGH"]).copy()
    adults_fasting_8h = adults_with_hba1c[adults_with_hba1c["PHAFSTHR"] >= 8].copy()
    adults_fasting_trig = adults_fasting_8h.dropna(subset=["LBXTLG"]).copy()

    # Also inspect BIOPRO non-fasting/general serum triglycerides LBXSTR if present
    has_lbxstr = "LBXSTR" in adults_with_hba1c.columns
    adults_with_biopro_trig = (
        int(adults_with_hba1c["LBXSTR"].notna().sum()) if has_lbxstr else 0
    )

    age_max = float(adults_fasting_8h["RIDAGEYR"].max()) if len(adults_fasting_8h) else None
    age_top_coded_count = int((adults_fasting_8h["RIDAGEYR"] >= 80).sum())

    audit = {
        "cycle": NHANES_CYCLE,
        "total_demo_rows": int(len(merged)),
        "adults_ge18_nonpregnant": int(len(adults)),
        "pregnant_excluded": pregnant_count,
        "adults_with_hba1c": int(len(adults_with_hba1c)),
        "adults_with_hba1c_and_fasting_ge8h": int(len(adults_fasting_8h)),
        "adults_fasting_ge8h_with_trigly_l": int(len(adults_fasting_trig)),
        "adults_with_hba1c_and_biopro_lbxstr": adults_with_biopro_trig,
        "ridageyr_max_in_fasting_cohort": age_max,
        "ridageyr_ge80_top_coded_count": age_top_coded_count,
        "fasting_cohort_missing_counts": {
            col: int(adults_fasting_8h[col].isna().sum())
            for col in ("RIDAGEYR", "RIAGENDR", "LBXTC", "LBXTLG", "LBXSCR", "LBXGH", "LBXGLU", "WTSAF2YR")
            if col in adults_fasting_8h.columns
        },
        "fasting_trig_cohort_missing_counts": {
            col: int(adults_fasting_trig[col].isna().sum())
            for col in ("RIDAGEYR", "RIAGENDR", "LBXTC", "LBXTLG", "LBXSCR", "LBXGH", "LBXGLU", "WTSAF2YR")
            if col in adults_fasting_trig.columns
        },
        "fasting_cohort_hba1c_ge_5_7_positive_rate": round(
            float((adults_fasting_8h["LBXGH"] >= 5.7).mean()), 4
        )
        if len(adults_fasting_8h)
        else None,
        "fasting_trig_cohort_hba1c_ge_5_7_positive_rate": round(
            float((adults_fasting_trig["LBXGH"] >= 5.7).mean()), 4
        )
        if len(adults_fasting_trig)
        else None,
    }
    return adults_fasting_trig, audit


def main() -> int:
    sources = download_nhanes_files()
    _, audit = load_and_audit_nhanes_cohort()
    print("NHANES_DOWNLOAD_OK:")
    print(json.dumps({"files": {k: v["rows"] for k, v in sources.items()}, "audit": audit}, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
