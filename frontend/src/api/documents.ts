import { apiRequest, getAccessToken } from "./client";
import type {
  DocumentDetail,
  DocumentBatchUploadResponse,
  DocumentPage,
  DocumentPayload,
  DocumentUploadResponse,
  DocumentVersion,
} from "../types/api";

export interface DocumentFilters {
  category: string;
  keyword: string;
  page: number;
}

export function getDocumentCategories(): Promise<string[]> {
  return apiRequest<string[]>("/documents/categories");
}

export function getDocuments(filters: DocumentFilters): Promise<DocumentPage> {
  const query = new URLSearchParams({
    page: String(filters.page),
    page_size: "10",
    sort_by: "updated_at",
    sort_order: "desc",
  });

  if (filters.keyword) {
    query.set("keyword", filters.keyword);
  }

  if (filters.category) {
    query.set("category", filters.category);
  }

  return apiRequest<DocumentPage>(`/documents/?${query.toString()}`);
}

export function getDocument(documentId: string): Promise<DocumentDetail> {
  return apiRequest<DocumentDetail>(`/documents/${documentId}`);
}

export function uploadDocument(
  file: File,
  category: string,
): Promise<DocumentUploadResponse> {
  const formData = new FormData();
  formData.append("file", file);
  formData.append("category", category.trim() || "未分类");

  return apiRequest<DocumentUploadResponse>("/documents/upload", {
    method: "POST",
    body: formData,
  });
}

export function uploadDocuments(
  files: File[],
  category: string,
): Promise<DocumentBatchUploadResponse> {
  const formData = new FormData();
  files.forEach((file) => formData.append("files", file));
  formData.append("category", category.trim() || "未分类");

  return apiRequest<DocumentBatchUploadResponse>("/documents/upload/batch", {
    method: "POST",
    body: formData,
  });
}

export function updateDocument(
  documentId: string,
  payload: DocumentPayload,
): Promise<DocumentDetail> {
  return apiRequest<DocumentDetail>(`/documents/${documentId}`, {
    method: "PUT",
    body: payload,
  });
}

export function createDocument(
  payload: DocumentPayload,
): Promise<DocumentDetail> {
  return apiRequest<DocumentDetail>("/documents/", {
    method: "POST",
    body: payload,
  });
}

export function deleteDocument(
  documentId: string,
): Promise<{ message: string; deleted_id: string }> {
  return apiRequest(`/documents/${documentId}`, {
    method: "DELETE",
  });
}

export function getDocumentVersions(
  documentId: string,
): Promise<DocumentVersion[]> {
  return apiRequest<DocumentVersion[]>(`/documents/${documentId}/versions`);
}

export function restoreDocumentVersion(
  documentId: string,
  versionNumber: number,
): Promise<DocumentDetail> {
  return apiRequest<DocumentDetail>(
    `/documents/${documentId}/versions/${versionNumber}/restore`,
    { method: "POST" },
  );
}

export function replaceDocumentFile(
  documentId: string,
  file: File,
): Promise<DocumentDetail> {
  const formData = new FormData();
  formData.append("file", file);
  return apiRequest<DocumentDetail>(`/documents/${documentId}/file`, {
    method: "PUT",
    body: formData,
  });
}

export async function downloadDocumentFile(
  documentId: string,
  filename: string,
): Promise<void> {
  const response = await fetch(
    `${import.meta.env.VITE_API_BASE_URL}/documents/${documentId}/download`,
    { headers: { Authorization: `Bearer ${getAccessToken()}` } },
  );
  if (!response.ok) {
    throw new Error("文件下载失败");
  }

  const url = URL.createObjectURL(await response.blob());
  const link = document.createElement("a");
  link.href = url;
  link.download = filename;
  link.click();
  URL.revokeObjectURL(url);
}
