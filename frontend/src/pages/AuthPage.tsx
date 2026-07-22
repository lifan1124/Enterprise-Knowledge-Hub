import { FormEvent, useState } from "react";
import { Navigate, useNavigate } from "react-router-dom";

import { login, register } from "../api/auth";
import { ApiError, getAccessToken } from "../api/client";

type AuthMode = "login" | "register";

function AuthPage() {
  const navigate = useNavigate();
  const [mode, setMode] = useState<AuthMode>("login");
  const [email, setEmail] = useState("");
  const [name, setName] = useState("");
  const [password, setPassword] = useState("");
  const [formError, setFormError] = useState("");
  const [formMessage, setFormMessage] = useState("");
  const [isSubmitting, setIsSubmitting] = useState(false);

  if (getAccessToken()) {
    return <Navigate to="/dashboard" replace />;
  }

  const isRegisterMode = mode === "register";

  function switchMode(nextMode: AuthMode) {
    setMode(nextMode);
    setFormError("");
    setFormMessage("");
  }

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setFormError("");
    setFormMessage("");
    setIsSubmitting(true);

    try {
      if (isRegisterMode) {
        await register({ email, name, password });
        setMode("login");
        setPassword("");
        setFormMessage("注册成功，请使用新账号登录。");
        return;
      }

      await login({ email, password });
      navigate("/dashboard", { replace: true });
    } catch (error) {
      setFormError(
        error instanceof ApiError ? error.message : "请求失败，请稍后再试。",
      );
    } finally {
      setIsSubmitting(false);
    }
  }

  return (
    <main className="auth-page">
      <section className="auth-intro">
        <p className="eyebrow">企业知识中心</p>
        <h1>企业知识中心</h1>
        <p>统一管理企业文档、分类与知识内容。</p>
      </section>

      <section className="auth-panel" aria-labelledby="auth-title">
        <div className="auth-tabs" role="tablist" aria-label="账户操作">
          <button
            className={mode === "login" ? "auth-tab active" : "auth-tab"}
            type="button"
            role="tab"
            aria-selected={mode === "login"}
            onClick={() => switchMode("login")}
          >
            登录
          </button>
          <button
            className={mode === "register" ? "auth-tab active" : "auth-tab"}
            type="button"
            role="tab"
            aria-selected={mode === "register"}
            onClick={() => switchMode("register")}
          >
            注册
          </button>
        </div>

        <h2 id="auth-title">{isRegisterMode ? "创建账号" : "欢迎登录"}</h2>

        <form className="auth-form" onSubmit={handleSubmit}>
          {isRegisterMode && (
            <label>
              姓名
              <input
                value={name}
                onChange={(event) => setName(event.target.value)}
                minLength={1}
                maxLength={50}
                required
              />
            </label>
          )}

          <label>
            邮箱
            <input
              type="email"
              value={email}
              onChange={(event) => setEmail(event.target.value)}
              required
            />
          </label>

          <label>
            密码
            <input
              type="password"
              value={password}
              onChange={(event) => setPassword(event.target.value)}
              minLength={8}
              required
            />
          </label>

          {formError && <p className="form-message error">{formError}</p>}
          {formMessage && <p className="form-message success">{formMessage}</p>}

          <button className="primary-button" type="submit" disabled={isSubmitting}>
            {isSubmitting ? "处理中..." : isRegisterMode ? "注册" : "登录"}
          </button>
        </form>
      </section>
    </main>
  );
}

export default AuthPage;
