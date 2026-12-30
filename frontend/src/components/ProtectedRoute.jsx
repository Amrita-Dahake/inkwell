import { Navigate, Outlet } from "react-router-dom";
import { useAuth, homeFor } from "../context/AuthContext.jsx";

// UI convenience only. The real authorization check happens in the backend on every request.
export default function ProtectedRoute({ role }) {
  const { user, loading } = useAuth();
  if (loading) return <p className="center-note">Loading your workspace…</p>;
  if (!user) return <Navigate to={role === "ADMIN" ? "/admin-login" : "/login"} replace />;
  if (role && user.role !== role) return <Navigate to={homeFor(user)} replace />;
  return <Outlet />;
}
