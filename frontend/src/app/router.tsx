import { Navigate, Route, Routes } from 'react-router-dom';
import { HomePage } from '../features/home';
import { XrayAnalysisPage } from '../features/xray-analysis';
import { LabAnalysisPage } from '../features/lab-analysis';
import { AppLayout } from '../shared/components/AppLayout';

export function AppRoutes() {
  return (
    <AppLayout>
      <Routes>
        <Route path="/" element={<HomePage />} />
        <Route path="/xray-analysis" element={<XrayAnalysisPage />} />
        <Route path="/lab-analysis" element={<LabAnalysisPage />} />
        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    </AppLayout>
  );
}
