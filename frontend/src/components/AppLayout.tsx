import {
  BookOpenText,
  CircleUserRound,
  FileText,
  LayoutDashboard,
  LogOut,
  MessageSquareText,
  UsersRound,
  ScrollText,
} from "lucide-react";
import { NavLink, Outlet, useLocation, useNavigate } from "react-router-dom";

import { logout } from "../api/auth";
import { clearAccessToken } from "../api/client";
import { CurrentUserProvider, useCurrentUser } from "../contexts/CurrentUserContext";

const pageNames: Record<string, string> = {
  "/dashboard": "仪表盘",
  "/documents": "文档中心",
  "/documents/upload": "上传文档",
  "/documents/create": "新建文档",
  "/ask": "知识问答",
  "/account": "个人账户",
  "/users": "用户管理",
};

const roleNames = {
  member: "普通成员",
  editor: "编辑者",
  admin: "管理员",
};

function ApplicationLayout() {
  const navigate = useNavigate();
  const location = useLocation();
  const { user, isLoading } = useCurrentUser();
  const pageName = pageNames[location.pathname] ?? "知识库";

  async function handleLogout() {
    try {
      await logout();
    } catch {
      clearAccessToken();
    }

    navigate("/login", { replace: true });
  }

  return (
    <div className="application-shell">
      <aside className="sidebar">
        <div className="brand">
          <span className="brand-mark"><BookOpenText aria-hidden="true" size={21} /></span>
          <span>
            <strong>企业知识中心</strong>
            <small>Enterprise Knowledge Hub</small>
          </span>
        </div>

        <nav className="sidebar-nav" aria-label="主导航">
          <p className="nav-group-label">工作台</p>
          <NavLink to="/dashboard" className="nav-link"><LayoutDashboard aria-hidden="true" size={18} /><span>仪表盘</span></NavLink>
          <NavLink to="/documents" className="nav-link"><FileText aria-hidden="true" size={18} /><span>文档中心</span></NavLink>
          <NavLink to="/ask" className="nav-link"><MessageSquareText aria-hidden="true" size={18} /><span>知识问答</span></NavLink>
          <p className="nav-group-label secondary">账户</p>
          <NavLink to="/account" className="nav-link"><CircleUserRound aria-hidden="true" size={18} /><span>个人账户</span></NavLink>
        {user?.role === "admin" && <NavLink to="/users" className="nav-link"><UsersRound aria-hidden="true" size={18} /><span>用户管理</span></NavLink>}
        {user?.role === "admin" && <NavLink to="/audit-logs" className="nav-link"><ScrollText aria-hidden="true" size={18} /><span>审计日志</span></NavLink>}
        </nav>

        <div className="sidebar-footer">
          <div className="sidebar-user">
            <span className="user-avatar">{user?.name?.slice(0, 1) ?? "-"}</span>
            <div><strong>{isLoading ? "正在加载..." : user?.name ?? "未识别用户"}</strong><span>{user ? roleNames[user.role] : ""}</span></div>
          </div>
          <button className="logout-button" type="button" onClick={handleLogout}><LogOut aria-hidden="true" size={17} /><span>退出登录</span></button>
        </div>
      </aside>

      <main className="application-content">
        <header className="topbar">
          <div><span>企业知识中心</span><strong>{pageName}</strong></div>
          {user && <div className="topbar-profile"><span>{user.email}</span><b className={`role-badge ${user.role}`}>{roleNames[user.role]}</b></div>}
        </header>
        <Outlet />
      </main>
    </div>
  );
}

function AppLayout() {
  return <CurrentUserProvider><ApplicationLayout /></CurrentUserProvider>;
}

export default AppLayout;
