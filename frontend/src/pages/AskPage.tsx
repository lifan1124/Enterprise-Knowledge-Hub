import { BookOpenCheck, Send, Sparkles } from "lucide-react";
import { FormEvent, useEffect, useState } from "react";
import { Link } from "react-router-dom";

import { askQuestion } from "../api/ai";
import { getDocumentCategories } from "../api/documents";
import { ApiError } from "../api/client";
import type { AskResponse } from "../types/api";

function AskPage() {
  const [question, setQuestion] = useState("");
  const [category, setCategory] = useState("");
  const [categories, setCategories] = useState<string[]>([]);
  const [answer, setAnswer] = useState<AskResponse | null>(null);
  const [error, setError] = useState("");
  const [isSubmitting, setIsSubmitting] = useState(false);

  useEffect(() => { getDocumentCategories().then(setCategories).catch(() => setCategories([])); }, []);

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!question.trim()) return;
    setError(""); setAnswer(null); setIsSubmitting(true);
    try { setAnswer(await askQuestion(question.trim(), category)); }
    catch (requestError) { setError(requestError instanceof ApiError && requestError.status === 503 ? "大模型服务尚未配置，请联系系统管理员设置 LLM_API_KEY。" : requestError instanceof ApiError ? requestError.message : "问答请求失败，请稍后再试。"); }
    finally { setIsSubmitting(false); }
  }

  return <div className="page-container ask-page"><header className="page-header"><div><p className="page-kicker">知识库</p><h1>知识问答</h1><p>系统会优先检索企业知识库；未覆盖的内容才使用通用知识补充。</p></div></header><form className="ask-form" onSubmit={handleSubmit}><label>问题<textarea rows={4} value={question} placeholder="例如：公司费用报销有哪些规定？" required onChange={(event) => setQuestion(event.target.value)} /></label><label>限定分类（可选）<select value={category} onChange={(event) => setCategory(event.target.value)}><option value="">全部分类</option>{categories.map((item) => <option key={item} value={item}>{item}</option>)}</select></label><button className="primary-button ask-submit" type="submit" disabled={isSubmitting}><Send aria-hidden="true" size={18} />{isSubmitting ? "正在生成回答..." : "开始提问"}</button></form>{error && <p className="page-error">{error}</p>}{answer && <section className="answer-section"><div className="section-title"><Sparkles aria-hidden="true" size={20} /><h2>回答</h2><span className={`answer-mode ${answer.answer_mode}`}>{answer.answer_mode === "knowledge_base" ? "企业知识库优先" : "通用知识回答"}</span></div><p>{answer.answer}</p><h3 className="answer-sources-title"><BookOpenCheck size={16} />参考文档</h3>{answer.sources.length ? <ul>{answer.sources.map((source) => <li key={source.id}><Link to={`/documents/${source.id}`}>{source.title}</Link></li>)}</ul> : <p className="empty-message">{answer.answer_mode === "knowledge_base" ? "此回答基于知识库实时统计，不对应单篇参考文档。" : "企业知识库中没有匹配的直接来源。"}</p>}</section>}</div>;
}

export default AskPage;
