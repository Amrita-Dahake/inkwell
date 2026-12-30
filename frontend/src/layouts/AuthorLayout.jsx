import { NavLink, Outlet, useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext.jsx";

export default function AuthorLayout() {
  const { user, logout } = useAuth();
  const nav = useNavigate();
  return (
    <div className="shell">
      <aside className="sidebar">
        <div className="brand">Inkwell</div>
        <nav>
          <NavLink to="/app" end>Dashboard</NavLink>
          <NavLink to="/app/new">Create</NavLink>
          <NavLink to="/app/publishers">Discover publishers</NavLink>
          <NavLink to="/app/tracker">Submission tracker</NavLink>
          <NavLink to="/app/profile">Author profile</NavLink>
        </nav>
        <div className="sidebar-foot">
          <div>{user.name}</div>
          <NavLink to="/change-password">Change password</NavLink><br/>
          <button className="link" onClick={() => { logout(); nav("/"); }}>Log out</button>
        </div>
      </aside>
      <main className="main"><Outlet /></main>
    </div>
  );
}
