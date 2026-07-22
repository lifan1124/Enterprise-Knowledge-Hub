import { ArrowLeft, Download, FileText, History, Pencil, RefreshCw, Trash2 } from "lucide-react";
import { useEffect, useState } from "react";
import { Link, useNavigate, useParams } from "react-router-dom";

import { deleteDocument, downloadDocumentFile, getDocument } from "../api/documents";
import { ApiError } from "../api/client";
import { useCurrentUser } from "../contexts/CurrentUserContext";
import { useToast } from "../contexts/ToastContext";
import type { DocumentDetail } from "../types/api";

const statusLabels = { draft: "草稿", published: "已发布", archived: "已归档" };
const visibilityLabels = { public: "公开", private: "私有", department: "部门可见" };

function DocumentDetailPage() {
  const { documentId } = useParams();
  const navigate = useNavigate();
  const { user } = useCurrentUser();
  const { notify } = useToast();
  const [document, setDocument] = useState<DocumentDetail | null>(null);
  const [error, setError] = useState("");
  const canManageDocuments = user?.role === "editor" || user?.role === "admin";

  useEffect(() => {
    if (!documentId) { setError("文档编号无效。"); return; }
    getDocument(documentId).then(setDocument).catch((requestError: unknown) => setError(requestError instanceof ApiError ? requestError.status === 404 ? "未找到该文档。" : requestError.message : "文档详情加载失败。"));
  }, [documentId]);

  async function handleDelete() {
    if (!document || !window.confirm(`确定删除“${document.title}”吗？`)) return;
    try { await deleteDocument(document.id); navigate("/documents", { replace: true }); }
    catch (requestError) { setError(requestError instanceof ApiError && requestError.status === 403 ? "当前账号没有删除权限。" : requestError instanceof ApiError ? requestError.message : "删除文档失败，请稍后再试。"); }
  }

  async function handleDownload() {
    if (!document?.original_filename) return;
    try { await downloadDocumentFile(document.id, document.original_filename); notify("附件下载已开始。"); }
    catch { setError("附件下载失败，请稍后再试。"); }
  }

  return <div className="page-container detail-page">
    <Link className="back-link" to="/documents"><ArrowLeft aria-hidden="true" size={18} />返回文档中心</Link>
    {error && <p className="page-error">{error}</p>}{!document && !error && <p className="page-loading">正在加载文档详情...</p>}
    {document && <article className="document-detail"><header className="document-detail-header"><div><p className="page-kicker">{document.category}</p><h1>{document.title}</h1><p>{document.summary}</p></div><div className="detail-actions"><Link className="icon-command" to={`/documents/${document.id}/versions`} aria-label="版本历史" title="版本历史"><History aria-hidden="true" size={18} /></Link>{canManageDocuments && <><Link className="icon-command" to={`/documents/${document.id}/edit`} aria-label="编辑文档" title="编辑文档"><Pencil aria-hidden="true" size={18} /></Link><button className="icon-command danger" type="button" onClick={handleDelete} aria-label="删除文档" title="删除文档"><Trash2 aria-hidden="true" size={18} /></button></>}<FileText aria-hidden="true" size={28} /></div></header><dl className="document-meta"><div><dt>状态</dt><dd>{statusLabels[document.status]}</dd></div><div><dt>可见范围</dt><dd>{visibilityLabels[document.visibility]}</dd></div><div><dt>更新时间</dt><dd>{new Intl.DateTimeFormat("zh-CN", { dateStyle: "medium", timeStyle: "short" }).format(new Date(document.updated_at))}</dd></div><div><dt>原始文件</dt><dd>{document.original_filename ?? "手动创建"}</dd></div></dl>{document.original_filename && <section className="attachment-bar"><div><strong>{document.original_filename}</strong><span>{document.file_size ? `${Math.ceil(document.file_size / 1024)} KB` : "已上传附件"}</span></div><div><button className="secondary-button compact-button" type="button" onClick={handleDownload}><Download size={16} />下载</button>{canManageDocuments && <Link className="secondary-button compact-button" to={`/documents/${document.id}/replace-file`}><RefreshCw size={16} />替换</Link>}</div></section>}<section className="document-content"><h2>文档内容</h2><div>{document.content}</div></section></article>}
  </div>;
}

export default DocumentDetailPage;
