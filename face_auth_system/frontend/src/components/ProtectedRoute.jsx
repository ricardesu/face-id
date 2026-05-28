import { Navigate } from "react-router-dom";
import { useAuth } from "../state/AuthContext.jsx";

export function ProtectedRoute({ children }) {
  const { token, loading } = useAuth();

  if (loading) {
    return <div className="grid min-h-screen place-items-center text-sm text-slate-500">Загрузка профиля...</div>;
  }

  return token ? children : <Navigate to="/login" replace />;
}
