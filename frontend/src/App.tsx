import { BrowserRouter, Navigate, Route, Routes } from "react-router-dom";

import AppLayout from "./components/AppLayout";
import ProtectedRoute from "./components/ProtectedRoute";
import AccountPage from "./pages/AccountPage";
import AskPage from "./pages/AskPage";
import AuthPage from "./pages/AuthPage";
import DashboardPage from "./pages/DashboardPage";
import DocumentDetailPage from "./pages/DocumentDetailPage";
import CreateDocumentPage from "./pages/CreateDocumentPage";
import DocumentEditorPage from "./pages/DocumentEditorPage";
import DocumentVersionsPage from "./pages/DocumentVersionsPage";
import DocumentsPage from "./pages/DocumentsPage";
import UploadDocumentPage from "./pages/UploadDocumentPage";
import UserManagementPage from "./pages/UserManagementPage";
import AuditLogPage from "./pages/AuditLogPage";
import ReplaceDocumentFilePage from "./pages/ReplaceDocumentFilePage";
import { ToastProvider } from "./contexts/ToastContext";

function App() {
  return (
    <ToastProvider><BrowserRouter>
      <Routes>
        <Route path="/login" element={<AuthPage />} />
        <Route element={<ProtectedRoute />}>
          <Route element={<AppLayout />}>
            <Route path="/dashboard" element={<DashboardPage />} />
            <Route path="/ask" element={<AskPage />} />
            <Route path="/documents" element={<DocumentsPage />} />
            <Route path="/documents/upload" element={<UploadDocumentPage />} />
            <Route path="/documents/create" element={<CreateDocumentPage />} />
            <Route path="/documents/:documentId" element={<DocumentDetailPage />} />
            <Route path="/documents/:documentId/edit" element={<DocumentEditorPage />} />
            <Route path="/documents/:documentId/versions" element={<DocumentVersionsPage />} />
            <Route path="/documents/:documentId/replace-file" element={<ReplaceDocumentFilePage />} />
            <Route path="/account" element={<AccountPage />} />
            <Route path="/users" element={<UserManagementPage />} />
            <Route path="/audit-logs" element={<AuditLogPage />} />
          </Route>
        </Route>
        <Route path="*" element={<Navigate to="/dashboard" replace />} />
      </Routes>
    </BrowserRouter></ToastProvider>
  );
}

export default App;
