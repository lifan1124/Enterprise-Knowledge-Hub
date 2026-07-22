import { ChevronLeft, ChevronRight, Search } from "lucide-react";
import { FormEvent, useEffect, useState } from "react";
import { Link } from "react-router-dom";

import { getDocumentCategories, getDocuments } from "../api/documents";
import { ApiError } from "../api/client";
import { useCurrentUser } from "../contexts/CurrentUserContext";
import type { DocumentPage } from "../types/api";

const statusLabels = {
  draft: "草稿",
  published: "已发布",
  archived: "已归档",
};

const visibilityLabels = {
  public: "公开",
  private: "私有",
  department: "部门可见",
};

function DocumentsPage() {
  const { user } = useCurrentUser();
  const [keywordInput, setKeywordInput] = useState("");
  const [keyword, setKeyword] = useState("");
  const [category, setCategory] = useState("");
  const [categories, setCategories] = useState<string[]>([]);
  const [documents, setDocuments] = useState<DocumentPage | null>(null);
  const [error, setError] = useState("");
  const canManageDocuments = user?.role === "editor" || user?.role === "admin";

  useEffect(() => {
    getDocumentCategories().then(setCategories).catch(() => setCategories([]));
  }, []);

  useEffect(() => {
    let isCurrent = true;
    setError("");
    setDocuments(null);

    getDocuments({ category, keyword, page: 1 })
      .then((page) => {
        if (isCurrent) {
          setDocuments(page);
        }
      })
      .catch((requestError: unknown) => {
        if (isCurrent) {
          setError(
            requestError instanceof ApiError
              ? requestError.message
              : "文档列表加载失败。",
          );
        }
      });

    return () => {
      isCurrent = false;
    };
  }, [category, keyword]);

  function handleSearch(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setKeyword(keywordInput.trim());
  }

  function changePage(nextPage: number) {
    if (!documents || nextPage < 1 || nextPage > documents.pages) {
      return;
    }

    setError("");
    getDocuments({ category, keyword, page: nextPage })
      .then(setDocuments)
      .catch((requestError: unknown) => {
        setError(
          requestError instanceof ApiError
            ? requestError.message
            : "文档列表加载失败。",
        );
      });
  }

  return (
    <div className="page-container">
      <header className="page-header">
        <div>
          <p className="page-kicker">知识库</p>
          <h1>文档中心</h1>
          <p>检索并浏览企业知识库中的文档。</p>
        </div>
        {canManageDocuments && (
          <div className="page-actions">
            <Link className="page-action secondary-action" to="/documents/create">新建文档</Link>
            <Link className="page-action" to="/documents/upload">上传文档</Link>
          </div>
        )}
      </header>

      <section className="document-controls" aria-label="文档筛选">
        <form className="search-form" onSubmit={handleSearch}>
          <Search aria-hidden="true" size={18} />
          <input
            value={keywordInput}
            onChange={(event) => setKeywordInput(event.target.value)}
            placeholder="按标题搜索文档"
            aria-label="搜索文档"
          />
          <button type="submit">搜索</button>
        </form>
        <label className="filter-select">
          <span>分类</span>
          <select value={category} onChange={(event) => setCategory(event.target.value)}>
            <option value="">全部分类</option>
            {categories.map((item) => (
              <option key={item} value={item}>{item}</option>
            ))}
          </select>
        </label>
      </section>

      {error && <p className="page-error">{error}</p>}
      {!documents && !error && <p className="page-loading">正在加载文档...</p>}

      {documents && (
        <section className="document-table-wrap">
          <div className="list-summary">共 {documents.total} 篇文档</div>
          {documents.items.length === 0 ? (
            <p className="empty-message">没有符合当前条件的文档。</p>
          ) : (
            <div className="document-table" role="table" aria-label="文档列表">
              <div className="document-table-head" role="row">
                <span role="columnheader">文档名称</span>
                <span role="columnheader">分类</span>
                <span role="columnheader">状态</span>
                <span role="columnheader">可见范围</span>
                <span role="columnheader">更新时间</span>
                <span role="columnheader">操作</span>
              </div>
              {documents.items.map((document) => (
                <div className="document-table-row" role="row" key={document.id}>
                  <strong role="cell">{document.title}</strong>
                  <span role="cell">{document.category}</span>
                  <span role="cell" className={`status-tag ${document.status}`}>
                    {statusLabels[document.status]}
                  </span>
                  <span role="cell">{visibilityLabels[document.visibility]}</span>
                  <time role="cell" dateTime={document.updated_at}>
                    {new Intl.DateTimeFormat("zh-CN", {
                      dateStyle: "medium",
                    }).format(new Date(document.updated_at))}
                  </time>
                  <Link className="table-link" role="cell" to={`/documents/${document.id}`}>
                    查看
                  </Link>
                </div>
              ))}
            </div>
          )}

          {documents.pages > 1 && (
            <div className="pagination">
              <button
                type="button"
                aria-label="上一页"
                disabled={documents.page === 1}
                onClick={() => changePage(documents.page - 1)}
              >
                <ChevronLeft aria-hidden="true" size={18} />
              </button>
              <span>第 {documents.page} / {documents.pages} 页</span>
              <button
                type="button"
                aria-label="下一页"
                disabled={documents.page === documents.pages}
                onClick={() => changePage(documents.page + 1)}
              >
                <ChevronRight aria-hidden="true" size={18} />
              </button>
            </div>
          )}
        </section>
      )}
    </div>
  );
}

export default DocumentsPage;
