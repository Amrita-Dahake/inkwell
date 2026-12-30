import { createContext, useContext, useEffect, useState, useCallback } from "react";
import { api, tokenStore } from "../services/api.js";

const AuthContext = createContext(null);
export const useAuth = () => useContext(AuthContext);

export const homeFor = (user) => (user?.role === "ADMIN" ? "/admin" : "/app");

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(!!tokenStore.get());

  useEffect(() => {
    if (!tokenStore.get()) return;
    api("/auth/me")
      .then(setUser)
      .catch(() => tokenStore.clear())
      .finally(() => setLoading(false));
  }, []);

  const finish = useCallback((res) => {
    tokenStore.set(res.access_token);
    setUser(res.user);
    return res.user;
  }, []);

  const login = (email, password, role) => api("/auth/login", { method: "POST", body: { email, password, role } }).then(finish);
  const register = (name, email, password) =>
    api("/auth/register", { method: "POST", body: { name, email, password } }).then(finish);
  const editorialRegister = (name,email,password,code) => api("/auth/editorial-register", {method:"POST",body:{name,email,password,code}}).then(finish);
  const logout = () => { tokenStore.clear(); setUser(null); };

  return <AuthContext.Provider value={{ user, loading, login, register, editorialRegister, logout }}>{children}</AuthContext.Provider>;
}
