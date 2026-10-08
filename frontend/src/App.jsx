import React from 'react';
import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import { AuthProvider } from './context/AuthContext';
import ProtectedRoute from './routes/ProtectedRoute';
import Layout from './layouts/Layout';
import Login from './pages/Login';
import Register from './pages/Register';
import StudentDashboard from './pages/StudentDashboard';
import TnpDashboard from './pages/TnpDashboard';
import StudentHome from './pages/StudentHome';
import StudentProfile from './pages/StudentProfile';
import StudentJobs from './pages/StudentJobs';
import StudentTests from './pages/StudentTests';
import {
  TnpJobsPlaceholder,
  TnpReadinessPlaceholder
} from './pages/Placeholders';
import { PageHeader } from './components/ui/PageHeader';

function App() {
  return (
    <AuthProvider>
      <BrowserRouter>
        <Routes>
          <Route path="/login" element={<Login />} />
          <Route path="/register" element={<Register />} />
          
          <Route element={<Layout />}>
            <Route path="/" element={<Navigate to="/login" replace />} />

            <Route element={<ProtectedRoute allowedRoles={['student']} />}>
              <Route path="/student" element={<StudentDashboard />}>
                <Route index element={<StudentHome />} />
                <Route path="profile" element={<StudentProfile />} />
                <Route path="jobs" element={<StudentJobs />} />
                <Route path="tests" element={<StudentTests />} />
              </Route>
            </Route>

            <Route element={<ProtectedRoute allowedRoles={['tnp', 'admin']} />}>
              <Route path="/tnp" element={<TnpDashboard />}>
                <Route index element={<PageHeader title="T&P Dashboard" description="Welcome back. Navigate using the menu." />} />
                <Route path="jobs" element={<TnpJobsPlaceholder />} />
                <Route path="readiness" element={<TnpReadinessPlaceholder />} />
              </Route>
            </Route>
          </Route>
        </Routes>
      </BrowserRouter>
    </AuthProvider>
  );
}

export default App;
