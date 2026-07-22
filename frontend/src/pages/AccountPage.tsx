import { KeyRound, UserRound } from "lucide-react";
import { FormEvent, useEffect, useState } from "react";

import { changePassword, getCurrentUser } from "../api/users";
import { ApiError } from "../api/client";
import type { UserPublic } from "../types/api";

function AccountPage() {
  const [user, setUser] = useState<UserPublic | null>(null);
  const [currentPassword, setCurrentPassword] = useState("");
  const [newPassword, setNewPassword] = useState("");
  const [message, setMessage] = useState("");
  const [error, setError] = useState("");
  const [isSubmitting, setIsSubmitting] = useState(false);

  useEffect(() => { getCurrentUser().then(setUser).catch(() => setError("账户信息加载失败。")); }, []);

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault(); setError(""); setMessage(""); setIsSubmitting(true);
    try { await changePassword({ current_password: currentPassword, new_password: newPassword }); setCurrentPassword(""); setNewPassword(""); setMessage("密码修改成功。"); }
    catch (requestError) { setError(requestError instanceof ApiError ? requestError.message : "密码修改失败，请稍后再试。"); }
    finally { setIsSubmitting(false); }
  }

  return <div className="page-container account-page">
    <header className="page-header"><div><p className="page-kicker">账户</p><h1>个人账户</h1><p>查看基本信息并修改登录密码。</p></div></header>
    {error && !user && <p className="page-error">{error}</p>}{!user && !error && <p className="page-loading">正在加载账户信息...</p>}
    {user && <section className="account-card"><UserRound aria-hidden="true" size={23} /><div><strong>{user.name}</strong><span>{user.email}</span></div></section>}
    <form className="password-form" onSubmit={handleSubmit}><div className="section-title"><KeyRound aria-hidden="true" size={20} /><h2>修改密码</h2></div><label>当前密码<input type="password" minLength={8} value={currentPassword} required onChange={(event) => setCurrentPassword(event.target.value)} /></label><label>新密码<input type="password" minLength={8} value={newPassword} required onChange={(event) => setNewPassword(event.target.value)} /></label>{error && <p className="page-error">{error}</p>}{message && <p className="form-message success">{message}</p>}<button className="primary-button" type="submit" disabled={isSubmitting}>{isSubmitting ? "正在保存..." : "更新密码"}</button></form>
  </div>;
}

export default AccountPage;
