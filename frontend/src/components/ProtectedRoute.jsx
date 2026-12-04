import { Navigate, Outlet } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import { Spinner } from './Notice';

export default function ProtectedRoute() {
  const { user, ready } = useAuth();
  if (!ready) return <Spinner />;
  return user ? <Outlet /> : <Navigate to="/login" replace />;
}
