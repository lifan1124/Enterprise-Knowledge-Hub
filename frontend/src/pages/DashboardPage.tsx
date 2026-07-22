import { FileText, FolderOpen, HelpCircle, Users } from "lucide-react";
import { useEffect, useState } from "react";
import { Link } from "react-router-dom";

import { getDashboardSummary } from "../api/dashboard";
import { ApiError } from "../api/client";
import type { DashboardSummary } from "../types/api";

const statDefinitions = [
  { key: "document_count", label: "文档总数", icon: FileText },
  { key: "category_count", label: "文档分类", icon: FolderOpen },
  { key: "user_count", label: "用户数量", icon: Users },
  { key: "ai_question_count", label: "问答次数", icon: HelpCircle },
] as const;

function DashboardPage() {
  const [summary, setSummary] = useState<DashboardSummary | null>(null);
  const [error, setError] = useState("");

  useEffect(() => {
    getDashboardSummary()
      .then(setSummary)
      .catch((requestError: unknown) => {
        setError(
          requestError instanceof ApiError
            ? requestError.message
            : "仪表盘数据加载失败。",
        );
      });
  }, []);

  return (
    <div className="page-container">
      <header className="page-header">
        <div>
          <p className="page-kicker">概览</p>
          <h1>仪表盘</h1>
          <p>查看企业知识库的当前使用情况。</p>
        </div>
        <Link className="page-action" to="/documents">查看文档</Link>
      </header>

      {error && <p className="page-error">{error}</p>}

      {!summary && !error && <p className="page-loading">正在加载数据...</p>}

      {summary && (
        <>
          <section className="stat-grid" aria-label="知识库统计">
            {statDefinitions.map(({ key, label, icon: Icon }) => (
              <article className="stat-item" key={key}>
                <Icon aria-hidden="true" size={20} />
                <span>{label}</span>
                <strong>{summary[key]}</strong>
              </article>
            ))}
          </section>

          <section className="dashboard-columns">
            <section className="data-section">
              <div className="section-heading">
                <h2>最近更新</h2>
                <Link to="/documents">全部文档</Link>
              </div>
              {summary.recent_documents.length === 0 ? (
                <p className="empty-message">暂时没有可查看的文档。</p>
              ) : (
                <ul className="document-preview-list">
                  {summary.recent_documents.map((document) => (
                    <li key={document.id}>
                      <FileText aria-hidden="true" size={18} />
                      <div>
                        <strong>{document.title}</strong>
                        <span>{document.category}</span>
                      </div>
                    </li>
                  ))}
                </ul>
              )}
            </section>

            <section className="data-section">
              <div className="section-heading">
                <h2>文档分类</h2>
              </div>
              {summary.top_categories.length === 0 ? (
                <p className="empty-message">暂无分类统计。</p>
              ) : (
                <ul className="category-list">
                  {summary.top_categories.map((category) => (
                    <li key={category.category}>
                      <span>{category.category}</span>
                      <strong>{category.count}</strong>
                    </li>
                  ))}
                </ul>
              )}
            </section>
          </section>
        </>
      )}
    </div>
  );
}

export default DashboardPage;
