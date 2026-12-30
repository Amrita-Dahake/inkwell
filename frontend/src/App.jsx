import { Routes, Route, Navigate } from "react-router-dom";
import ProtectedRoute from "./components/ProtectedRoute.jsx";
import AuthorLayout from "./layouts/AuthorLayout.jsx";
import Landing from "./pages/Landing.jsx";
import { Login, Register, ForgotPassword, ResetPassword, ChangePassword } from "./pages/AuthPages.jsx";
import Dashboard from "./pages/author/Dashboard.jsx";
import CreateProject from "./pages/author/CreateProject.jsx";
import Editor from "./pages/author/Editor.jsx";
import Publishers from "./pages/author/Publishers.jsx";
import Tracker from "./pages/author/Tracker.jsx";
import Profile from "./pages/author/Profile.jsx";
import AdminHome from "./pages/admin/AdminHome.jsx";

export default function App() {
  return (
    <Routes>
      <Route path="/" element={<Landing />} />
      <Route path="/login" element={<Login />} />
      <Route path="/admin-login" element={<Login role="ADMIN" />} />
      <Route path="/register" element={<Register />} />
      <Route path="/editorial-register" element={<Register role="ADMIN" />} />
      <Route path="/forgot-password" element={<ForgotPassword />} />
      <Route path="/reset-password" element={<ResetPassword />} />
      <Route path="/change-password" element={<ChangePassword />} />

      <Route element={<ProtectedRoute role="AUTHOR" />}>
        <Route path="/app" element={<AuthorLayout />}>
          <Route index element={<Dashboard />} />
          <Route path="project/:id" element={<Editor />} />
          <Route path="publishers" element={<Publishers />} />
          <Route path="tracker" element={<Tracker />} />
          <Route path="profile" element={<Profile />} />
          <Route path="new" element={<CreateProject />} />
        </Route>
      </Route>

      <Route element={<ProtectedRoute role="ADMIN" />}>
        <Route path="/admin" element={<AdminHome />} />
      </Route>

      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  );
}
