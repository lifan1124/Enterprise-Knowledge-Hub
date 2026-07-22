export interface DashboardDocumentPreview {
  id: string;
  title: string;
  category: string;
}

export interface DashboardCategoryStat {
  category: string;
  count: number;
}

export interface DashboardSummary {
  document_count: number;
  user_count: number;
  category_count: number;
  ai_question_count: number;
  recent_documents: DashboardDocumentPreview[];
  top_categories: DashboardCategoryStat[];
}

export interface DocumentItem {
  id: string;
  title: string;
  category: string;
  status: "draft" | "published" | "archived";
  visibility: "public" | "private" | "department";
  updated_at: string;
}

export interface DocumentPage {
  items: DocumentItem[];
  total: number;
  page: number;
  page_size: number;
  pages: number;
}

export interface DocumentDetail {
  id: string;
  title: string;
  category: string;
  summary: string;
  content: string;
  status: "draft" | "published" | "archived";
  visibility: "public" | "private" | "department";
  created_by: string | null;
  created_at: string;
  updated_at: string;
  original_filename: string | null;
  file_size: number | null;
  mime_type: string | null;
  processing_status: string;
}

export interface DocumentUploadResponse {
  id: string;
  filename: string;
  processing_status: string;
}

export interface DocumentBatchUploadItem {
  filename: string;
  id: string | null;
  processing_status: string | null;
  error: string | null;
}

export interface DocumentBatchUploadResponse {
  uploaded_count: number;
  failed_count: number;
  items: DocumentBatchUploadItem[];
}

export interface DocumentPayload {
  title: string;
  category: string;
  summary: string;
  content: string;
  status: "draft" | "published" | "archived";
  visibility: "public" | "private" | "department";
}

export interface UserPublic {
  id: string;
  email: string;
  name: string;
  role: "member" | "editor" | "admin";
  is_active: boolean;
}

export interface AskResponse {
  answer: string;
  sources: { id: string; title: string }[];
  answer_mode: "knowledge_base" | "general";
}

export interface DocumentVersion {
  id: number;
  version_number: number;
  title: string;
  category: string;
  summary: string;
  content: string;
  updated_by: string | null;
  created_at: string;
}

export interface AuditLog {
  id: number;
  actor_id: string | null;
  action: string;
  entity_type: string;
  entity_id: string | null;
  detail: string | null;
  created_at: string;
  actor_name: string | null;
  actor_email: string | null;
  entity_name: string | null;
}
