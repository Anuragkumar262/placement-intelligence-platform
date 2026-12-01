import React, { useContext } from 'react';
import { Navigate, Outlet } from 'react-router-dom';
import { AuthContext } from '../context/AuthContext';

const normalizeRole = (role) => {
  if (!role) return '';
  const r = role.toString().trim().toLowerCase();
  if (r === 'tpo' || r === 'tnp') return 'tnp';
  if (r === 'admin') return 'admin';
  return 'student';
};

const ProtectedRoute = ({ allowedRoles }) => {
  const { user, loading, logout } = useContext(AuthContext);

  if (loading) {
    return (
      <div className="flex h-screen items-center justify-center bg-gray-50">
        <div className="text-lg font-medium text-gray-600">Loading...</div>
      </div>
    );
  }

  if (!user) {
    return <Navigate to="/login" replace />;
  }

  const userRole = normalizeRole(user.role);
  const normalizedAllowed = allowedRoles?.map(r => normalizeRole(r));

  if (normalizedAllowed && !normalizedAllowed.includes(userRole)) {
    if (userRole === 'student') {
      return <Navigate to="/student" replace />;
    } else if (userRole === 'tnp' || userRole === 'admin') {
      return <Navigate to="/tnp" replace />;
    }
    if (logout) logout();
    return <Navigate to="/login" replace />;
  }

  return <Outlet />;
};

export default ProtectedRoute;
