import { ArrowLeft, RefreshCw } from "lucide-react";
import { ChangeEvent, FormEvent, useState } from "react";
import { Link, useNavigate, useParams } from "react-router-dom";

import { replaceDocumentFile } from "../api/documents";
import { ApiError } from "../api/client";
import { useToast } from "../contexts/ToastContext";

function ReplaceDocumentFilePage() {
  const { documentId } = useParams();
  const navigate = useNavigate();
  const { notify } = useToast();
  const [file, setFile] = useState<File | null>(null);
  const [error, setError] = useState("");
  const [isSubmitting, setIsSubmitting] = useState(false);

  function handleFileChange(event: ChangeEvent<HTMLInputElement>) {
    setFile(event.target.files?.[0] ?? null);
    setError("");
  }

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!documentId || !file) { setError("请选择需要替换的文件。"); return; }
    setIsSubmitting(true); setError("");
    try {
      await replaceDocumentFile(documentId, file);
      notify("附件已替换，当前内容已保存为历史版本。");
      navigate(`/documents/${documentId}`, { replace: true });
    } catch (requestError) {
      setError(requestError instanceof ApiError ? requestError.message : "附件替换失败，请稍后再试。");
    } finally { setIsSubmitting(false); }
  }

  return <div className="page-container upload-page"><Link className="back-link" to={documentId ? `/documents/${documentId}` : "/documents"}><ArrowLeft size={18} />返回文档详情</Link><header className="page-header"><div><p className="page-kicker">知识库</p><h1>替换附件</h1><p>替换后会重新解析正文，并保留替换前的文档快照。</p></div></header><form className="upload-form" onSubmit={handleSubmit}><label className="file-input-label"><span>选择替换文件</span><input type="file" accept=".txt,.pdf,.docx" required onChange={handleFileChange} /><small>{file?.name ?? "支持 TXT、PDF 和 DOCX 格式"}</small></label>{error && <p className="page-error">{error}</p>}<button className="primary-button upload-submit" type="submit" disabled={isSubmitting}><RefreshCw size={18} />{isSubmitting ? "正在替换..." : "替换附件"}</button></form></div>;
}

export default ReplaceDocumentFilePage;
