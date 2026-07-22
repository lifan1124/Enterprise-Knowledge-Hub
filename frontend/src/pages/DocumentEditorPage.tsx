import { ArrowLeft, Save } from "lucide-react";
import { FormEvent, useEffect, useState } from "react";
import { Link, useNavigate, useParams } from "react-router-dom";

import { getDocument, updateDocument } from "../api/documents";
import { ApiError } from "../api/client";
import type { DocumentPayload } from "../types/api";

const emptyDocument: DocumentPayload = { title: "", category: "", summary: "", content: "", status: "published", visibility: "public" };

function DocumentEditorPage() {
  const { documentId } = useParams();
  const navigate = useNavigate();
  const [payload, setPayload] = useState<DocumentPayload>(emptyDocument);
  const [error, setError] = useState("");
  const [isLoading, setIsLoading] = useState(true);
  const [isSubmitting, setIsSubmitting] = useState(false);

  useEffect(() => {
    if (!documentId) { setError("文档编号无效。"); setIsLoading(false); return; }
    getDocument(documentId)
      .then((document) => setPayload({ title: document.title, category: document.category, summary: document.summary, content: document.content, status: document.status, visibility: document.visibility }))
      .catch(() => setError("文档加载失败，无法编辑。"))
      .finally(() => setIsLoading(false));
  }, [documentId]);

  function updateField<Key extends keyof DocumentPayload>(key: Key, value: DocumentPayload[Key]) {
    setPayload((current) => ({ ...current, [key]: value }));
  }

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!documentId) return;
    setIsSubmitting(true); setError("");
    try {
      await updateDocument(documentId, payload);
      navigate(`/documents/${documentId}`, { replace: true });
    } catch (requestError) {
      setError(requestError instanceof ApiError && requestError.status === 403 ? "当前账号没有编辑权限。" : requestError instanceof ApiError ? requestError.message : "保存文档失败，请稍后再试。");
    } finally { setIsSubmitting(false); }
  }

  return (
    <div className="page-container editor-page">
      <Link className="back-link" to={documentId ? `/documents/${documentId}` : "/documents"}><ArrowLeft aria-hidden="true" size={18} />返回文档详情</Link>
      <header className="page-header"><div><p className="page-kicker">知识库</p><h1>编辑文档</h1><p>修改内容后将自动保留一份历史快照。</p></div></header>
      {isLoading && <p className="page-loading">正在加载文档...</p>}
      {error && <p className="page-error">{error}</p>}
      {!isLoading && !error && <form className="editor-form" onSubmit={handleSubmit}>
        <label>标题<input value={payload.title} maxLength={100} required onChange={(event) => updateField("title", event.target.value)} /></label>
        <div className="form-row">
          <label>分类<input value={payload.category} maxLength={50} required onChange={(event) => updateField("category", event.target.value)} /></label>
          <label>状态<select value={payload.status} onChange={(event) => updateField("status", event.target.value as DocumentPayload["status"])}><option value="draft">草稿</option><option value="published">已发布</option><option value="archived">已归档</option></select></label>
          <label>可见范围<select value={payload.visibility} onChange={(event) => updateField("visibility", event.target.value as DocumentPayload["visibility"])}><option value="public">公开</option><option value="department">部门可见</option><option value="private">私有</option></select></label>
        </div>
        <label>摘要<textarea value={payload.summary} required rows={3} onChange={(event) => updateField("summary", event.target.value)} /></label>
        <label>正文<textarea value={payload.content} required rows={15} onChange={(event) => updateField("content", event.target.value)} /></label>
        <button className="primary-button editor-submit" type="submit" disabled={isSubmitting}><Save aria-hidden="true" size={18} />{isSubmitting ? "正在保存..." : "保存修改"}</button>
      </form>}
    </div>
  );
}

export default DocumentEditorPage;
