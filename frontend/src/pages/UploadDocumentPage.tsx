import { ArrowLeft, Upload } from "lucide-react";
import { ChangeEvent, FormEvent, useState } from "react";
import { Link, useNavigate } from "react-router-dom";

import { uploadDocuments } from "../api/documents";
import { ApiError } from "../api/client";
import type { DocumentBatchUploadResponse } from "../types/api";

function UploadDocumentPage() {
  const navigate = useNavigate();
  const [files, setFiles] = useState<File[]>([]);
  const [category, setCategory] = useState("");
  const [result, setResult] = useState<DocumentBatchUploadResponse | null>(null);
  const [error, setError] = useState("");
  const [isSubmitting, setIsSubmitting] = useState(false);

  function handleFileChange(event: ChangeEvent<HTMLInputElement>) {
    setFiles(Array.from(event.target.files ?? []));
    setError("");
    setResult(null);
  }

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();

    if (!files.length) {
      setError("请选择至少一个需要上传的文件。");
      return;
    }

    setIsSubmitting(true);
    setError("");

    try {
      setResult(await uploadDocuments(files, category));
    } catch (requestError) {
      if (requestError instanceof ApiError && requestError.status === 403) {
        setError("当前账号没有上传权限，请使用编辑者或管理员账号。");
      } else {
        setError(
          requestError instanceof ApiError
            ? requestError.message
            : "文档上传失败，请稍后再试。",
        );
      }
    } finally {
      setIsSubmitting(false);
    }
  }

  return (
    <div className="page-container upload-page">
      <Link className="back-link" to="/documents">
        <ArrowLeft aria-hidden="true" size={18} />
        返回文档中心
      </Link>

      <header className="page-header">
        <div>
          <p className="page-kicker">知识库</p>
          <h1>上传文档</h1>
          <p>可一次上传多个 TXT、PDF 或 DOCX 文件，单个文件不超过 10 MB。</p>
        </div>
      </header>

      <form className="upload-form" onSubmit={handleSubmit}>
        <label className="file-input-label">
          <span>选择文件</span>
          <input type="file" accept=".txt,.pdf,.docx" multiple onChange={handleFileChange} required />
          <small>{files.length ? `已选择 ${files.length} 个文件` : "尚未选择文件"}</small>
        </label>

        {files.length > 0 && <ul className="selected-file-list">{files.map((file) => <li key={`${file.name}-${file.lastModified}`}>{file.name}</li>)}</ul>}

        <label>
          文档分类
          <input
            value={category}
            maxLength={50}
            placeholder="例如：人力资源"
            onChange={(event) => setCategory(event.target.value)}
          />
        </label>

        {error && <p className="page-error">{error}</p>}

        <button className="primary-button upload-submit" type="submit" disabled={isSubmitting}>
          <Upload aria-hidden="true" size={18} />
          {isSubmitting ? "正在批量上传..." : `上传 ${files.length || ""} 个文档`}
        </button>
      </form>

      {result && <section className="upload-result"><strong>上传完成：成功 {result.uploaded_count} 个，失败 {result.failed_count} 个</strong><ul>{result.items.map((item) => <li className={item.error ? "failed" : "success"} key={`${item.filename}-${item.id ?? "failed"}`}>{item.filename}{item.error ? `：${item.error}` : "：已入库"}</li>)}</ul><button className="secondary-button" type="button" onClick={() => navigate("/documents")}>查看文档中心</button></section>}
    </div>
  );
}

export default UploadDocumentPage;
