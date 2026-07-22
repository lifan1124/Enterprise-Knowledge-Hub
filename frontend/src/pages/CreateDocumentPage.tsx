import { ArrowLeft, FilePlus2 } from "lucide-react";
import { FormEvent, useState } from "react";
import { Link, useNavigate } from "react-router-dom";

import { createDocument } from "../api/documents";
import { ApiError } from "../api/client";
import { useCurrentUser } from "../contexts/CurrentUserContext";
import type { DocumentPayload } from "../types/api";

const initialPayload: DocumentPayload = { title: "", category: "", summary: "", content: "", status: "published", visibility: "public" };

function CreateDocumentPage() {
  const navigate = useNavigate();
  const { user, isLoading } = useCurrentUser();
  const [payload, setPayload] = useState<DocumentPayload>(initialPayload);
  const [error, setError] = useState("");
  const [isSubmitting, setIsSubmitting] = useState(false);
  const canManageDocuments = user?.role === "editor" || user?.role === "admin";

  function updateField<Key extends keyof DocumentPayload>(key: Key, value: DocumentPayload[Key]) { setPayload((current) => ({ ...current, [key]: value })); }
  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault(); setError(""); setIsSubmitting(true);
    try { const document = await createDocument(payload); navigate(`/documents/${document.id}`, { replace: true }); }
    catch (requestError) { setError(requestError instanceof ApiError ? requestError.status === 403 ? "当前账号没有创建文档的权限。" : requestError.message : "创建文档失败，请稍后再试。"); }
    finally { setIsSubmitting(false); }
  }

  return <div className="page-container editor-page"><Link className="back-link" to="/documents"><ArrowLeft aria-hidden="true" size={18} />返回文档中心</Link><header className="page-header"><div><p className="page-kicker">知识库</p><h1>新建文档</h1><p>直接录入企业知识内容，并设置发布状态与可见范围。</p></div></header>{isLoading && <p className="page-loading">正在确认账户权限...</p>}{!isLoading && !canManageDocuments && <p className="page-error">当前账号没有创建文档的权限。</p>}{!isLoading && canManageDocuments && <form className="editor-form" onSubmit={handleSubmit}><label>标题<input value={payload.title} maxLength={100} required onChange={(event) => updateField("title", event.target.value)} /></label><div className="form-row"><label>分类<input value={payload.category} maxLength={50} required onChange={(event) => updateField("category", event.target.value)} /></label><label>状态<select value={payload.status} onChange={(event) => updateField("status", event.target.value as DocumentPayload["status"])}><option value="draft">草稿</option><option value="published">已发布</option><option value="archived">已归档</option></select></label><label>可见范围<select value={payload.visibility} onChange={(event) => updateField("visibility", event.target.value as DocumentPayload["visibility"])}><option value="public">公开</option><option value="department">部门可见</option><option value="private">私有</option></select></label></div><label>摘要<textarea value={payload.summary} required rows={3} onChange={(event) => updateField("summary", event.target.value)} /></label><label>正文<textarea value={payload.content} required rows={15} onChange={(event) => updateField("content", event.target.value)} /></label>{error && <p className="page-error">{error}</p>}<button className="primary-button editor-submit" type="submit" disabled={isSubmitting}><FilePlus2 aria-hidden="true" size={18} />{isSubmitting ? "正在创建..." : "创建文档"}</button></form>}</div>;
}

export default CreateDocumentPage;
