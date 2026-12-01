import React, { useState, useContext } from 'react';
import { useNavigate, Link, Navigate } from 'react-router-dom';
import { AuthContext } from '../context/AuthContext';
import { Input } from '../components/ui/Input';
import { Button } from '../components/ui/Button';

const Login = () => {
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState(null);
  const [isSubmitting, setIsSubmitting] = useState(false);
  const { login, logout, user } = useContext(AuthContext);
  const navigate = useNavigate();

  const normalizedRole = ((user?.role || '').toLowerCase() === 'tpo') ? 'tnp' : (user?.role || '').toLowerCase();

  if (user) {
    return (
      <div className="flex h-screen items-center justify-center bg-slate-50 px-4">
        <div className="w-full max-w-md bg-white p-8 rounded-xl shadow-sm border border-slate-200 text-center">
          <div className="w-12 h-12 bg-indigo-600 rounded-xl flex items-center justify-center mx-auto mb-4">
            <span className="text-white font-bold text-2xl">P</span>
          </div>
          <h2 className="text-xl font-bold text-slate-900">Already Signed In</h2>
          <div className="my-4 p-3 bg-slate-50 rounded-lg border border-slate-200 text-sm">
            <p className="text-xs text-slate-500 uppercase tracking-wider font-semibold">Active Session</p>
            <p className="font-medium text-slate-900 mt-0.5">{user.email}</p>
            <p className="text-xs text-indigo-600 font-semibold uppercase mt-1">Role: {normalizedRole.toUpperCase()}</p>
          </div>
          <div className="space-y-3">
            <Button
              className="w-full py-2.5"
              onClick={() => navigate(normalizedRole === 'student' ? '/student' : '/tnp')}
            >
              Continue to Dashboard
            </Button>
            <Button
              variant="outline"
              className="w-full py-2.5 text-rose-600 hover:text-rose-700 hover:bg-rose-50 border-rose-200"
              onClick={logout}
            >
              Sign Out & Switch Account
            </Button>
          </div>
        </div>
      </div>
    );
  }

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError(null);
    setIsSubmitting(true);
    try {
      await login(email, password);
    } catch (err) {
      setError(err.response?.data?.detail || 'Login failed. Please check your credentials.');
    } finally {
      setIsSubmitting(false);
    }
  };

  return (
    <div className="flex h-screen items-center justify-center bg-slate-50 px-4">
      <div className="w-full max-w-md bg-white p-8 rounded-xl shadow-sm border border-slate-200">
        <div className="text-center mb-8">
          <div className="w-12 h-12 bg-indigo-600 rounded-xl flex items-center justify-center mx-auto mb-4">
            <span className="text-white font-bold text-2xl">P</span>
          </div>
          <h2 className="text-2xl font-bold text-slate-900 tracking-tight">Placement Intelligence</h2>
          <p className="text-sm text-slate-500 mt-1">Unified Portal for Students & T&P Admins</p>
          <div className="mt-2 inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full bg-slate-100 text-xs text-slate-600 font-medium">
            <span>🎓 Student & 🏢 TPO Admin Login</span>
          </div>
        </div>
        
        {error && (
          <div className="mb-6 p-4 bg-rose-50 text-rose-700 text-sm font-medium rounded-md border border-rose-100 flex items-start gap-3">
             <div className="mt-0.5">⚠️</div>
             <div>{error}</div>
          </div>
        )}
        
        <form onSubmit={handleSubmit} className="space-y-5">
          <Input
            label="Email Address"
            type="email"
            required
            placeholder="you@example.com"
            value={email}
            onChange={(e) => setEmail(e.target.value)}
          />
          <Input
            label="Password"
            type="password"
            required
            placeholder="••••••••"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
          />
          <Button
            type="submit"
            isLoading={isSubmitting}
            className="w-full py-2.5 text-base"
          >
            Sign In
          </Button>
        </form>
        
        <p className="mt-6 text-center text-sm text-slate-600">
          Don't have an account? <Link to="/register" className="text-indigo-600 font-medium hover:underline focus:outline-none focus:ring-2 focus:ring-indigo-500 rounded-sm">Register here</Link>
        </p>
      </div>
    </div>
  );
};

export default Login;
