import { ClipboardList } from "lucide-react";
import { useEffect, useState } from "react";

import { getAuditLogs } from "../api/audit";
import { ApiError } from "../api/client";
import type { AuditLog } from "../types/api";

const actionLabels: Record<string, string> = {
  "document.create": "创建文档", "document.update": "编辑文档", "document.delete": "删除文档", "document.upload": "上传文档", "document.file.replace": "替换附件", "document.version.restore": "恢复版本", "user.create": "创建用户", "user.update": "修改用户", "user.password.change": "修改个人密码", "user.password.reset": "重置用户密码",
};

function getActorLabel(log: AuditLog) {
  if (!log.actor_name) return log.actor_id ?? "系统";
  return log.actor_email
    ? `${log.actor_name}（${log.actor_email}）`
    : log.actor_name;
}

function getEntityLabel(log: AuditLog) {
  if (!log.entity_name) return log.entity_id ?? "未知对象";
  return log.entity_id
    ? `${log.entity_name}（${log.entity_id}）`
    : log.entity_name;
}

function AuditLogPage() {
  const [logs, setLogs] = useState<AuditLog[]>([]);
  const [error, setError] = useState("");
  useEffect(() => { getAuditLogs().then(setLogs).catch((requestError: unknown) => setError(requestError instanceof ApiError && requestError.status === 403 ? "当前账号没有查看审计日志的权限。" : "审计日志加载失败。")); }, []);
  return <div className="page-container"><header className="page-header"><div><p className="page-kicker">系统管理</p><h1>审计日志</h1><p>查看文档和账户的关键操作记录。</p></div></header>{error && <p className="page-error">{error}</p>}{!error && <section className="audit-list">{logs.length === 0 ? <p className="empty-message">暂时没有审计记录。</p> : logs.map((log) => <article className="audit-item" key={log.id}><span className="audit-icon"><ClipboardList size={17} /></span><div><strong>{actionLabels[log.action] ?? log.action}</strong><p>操作者：{getActorLabel(log)}　对象：{getEntityLabel(log)}{log.detail ? `　${log.detail}` : ""}</p></div><time>{new Intl.DateTimeFormat("zh-CN", { dateStyle: "medium", timeStyle: "short" }).format(new Date(log.created_at))}</time></article>)}</section>}</div>;
}

export default AuditLogPage;
