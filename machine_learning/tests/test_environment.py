from pathlib import Path
import sys

import cv2
import joblib
import notebook
import numpy as np
import pandas as pd
from PIL import Image
from sklearn.preprocessing import StandardScaler
import torch
import torchvision
from torchvision import transforms


def test_python_runtime_version() -> None:
    assert sys.version_info[:3] == (3, 14, 8)


def test_pytorch_and_torchvision_cpu_execution() -> None:
    tensor = torch.tensor([[1.0, 2.0], [3.0, 4.0]], dtype=torch.float32)
    result = torch.matmul(tensor, tensor.T)
    assert result.device.type == "cpu"
    assert tuple(result.shape) == (2, 2)

    image = Image.fromarray(np.zeros((64, 64, 3), dtype=np.uint8))
    pipeline = transforms.Compose([transforms.Resize((32, 32)), transforms.ToTensor()])
    output = pipeline(image)
    assert tuple(output.shape) == (3, 32, 32)
    assert torchvision.__version__.endswith("+cpu")


def test_opencv_headless_and_pillow_processing() -> None:
    synthetic_rgb = np.zeros((48, 48, 3), dtype=np.uint8)
    synthetic_rgb[12:36, 12:36] = 200

    gray = cv2.cvtColor(synthetic_rgb, cv2.COLOR_RGB2GRAY)
    resized = cv2.resize(gray, (24, 24), interpolation=cv2.INTER_AREA)
    assert resized.shape == (24, 24)

    pil_image = Image.fromarray(resized, mode="L")
    assert pil_image.size == (24, 24)
    assert pil_image.mode == "L"


def test_numpy_pandas_sklearn_and_joblib_roundtrip(tmp_path: Path) -> None:
    df = pd.DataFrame({"feature_a": [1.0, 2.0, 3.0], "feature_b": [10.0, 20.0, 30.0]})
    scaler = StandardScaler()
    scaled = scaler.fit_transform(df.to_numpy())
    assert scaled.shape == (3, 2)
    assert np.allclose(scaled.mean(axis=0), 0.0, atol=1e-7)

    artifact_file = tmp_path / "smoke_scaler.joblib"
    joblib.dump(scaler, artifact_file)
    restored = joblib.load(artifact_file)
    assert np.allclose(restored.transform(df.to_numpy()), scaled)


def test_jupyter_notebook_available() -> None:
    assert isinstance(notebook.__version__, str)
    assert len(notebook.__version__) > 0
