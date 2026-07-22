import { ArrowLeft, History } from "lucide-react";
import { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";

import { getDocumentVersions } from "../api/documents";
import { restoreDocumentVersion } from "../api/documents";
import { ApiError } from "../api/client";
import { useCurrentUser } from "../contexts/CurrentUserContext";
import { useToast } from "../contexts/ToastContext";
import type { DocumentVersion } from "../types/api";

function DocumentVersionsPage() {
  const { documentId } = useParams();
  const [versions, setVersions] = useState<DocumentVersion[]>([]);
  const [error, setError] = useState("");
  const [isLoading, setIsLoading] = useState(true);
  const [expandedId, setExpandedId] = useState<number | null>(null);
  const { user } = useCurrentUser();
  const { notify } = useToast();
  const canRestore = user?.role === "admin" || user?.role === "editor";

  useEffect(() => {
    if (!documentId) { setError("文档编号无效。"); setIsLoading(false); return; }
    getDocumentVersions(documentId)
      .then(setVersions)
      .catch((requestError: unknown) => setError(requestError instanceof ApiError && requestError.status === 404 ? "未找到该文档。" : "版本历史加载失败。"))
      .finally(() => setIsLoading(false));
  }, [documentId]);

  async function handleRestore(versionNumber: number) {
    if (!documentId || !window.confirm(`确定恢复到版本 ${versionNumber} 吗？`)) return;
    try { await restoreDocumentVersion(documentId, versionNumber); notify("版本已恢复，并保存了恢复前的内容。"); }
    catch (requestError) { setError(requestError instanceof ApiError ? requestError.message : "版本恢复失败。 "); }
  }

  return <div className="page-container versions-page">
    <Link className="back-link" to={documentId ? `/documents/${documentId}` : "/documents"}><ArrowLeft aria-hidden="true" size={18} />返回文档详情</Link>
    <header className="page-header"><div><p className="page-kicker">知识库</p><h1>版本历史</h1><p>每次保存修改前，系统都会保留当前内容的快照。</p></div></header>
    {isLoading && <p className="page-loading">正在加载版本历史...</p>}{error && <p className="page-error">{error}</p>}
    {!isLoading && !error && (versions.length === 0 ? <p className="empty-message">该文档尚未产生历史版本。</p> : <section className="versions-list">{versions.map((version) => <article className="version-item" key={version.id}><button type="button" className="version-summary" onClick={() => setExpandedId(expandedId === version.id ? null : version.id)}><History aria-hidden="true" size={18} /><span>版本 {version.version_number}</span><time>{new Intl.DateTimeFormat("zh-CN", { dateStyle: "medium", timeStyle: "short" }).format(new Date(version.created_at))}</time></button>{expandedId === version.id && <div className="version-content"><h2>{version.title}</h2><p className="version-category">{version.category}</p><h3>摘要</h3><p>{version.summary}</p><h3>正文</h3><div>{version.content}</div>{canRestore && <button className="secondary-button restore-button" type="button" onClick={() => handleRestore(version.version_number)}>恢复此版本</button>}</div>}</article>)}</section>)}
  </div>;
}

export default DocumentVersionsPage;
