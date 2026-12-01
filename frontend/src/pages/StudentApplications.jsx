import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import client from '../api/client';
import { PageHeader } from '../components/ui/PageHeader';
import { LoadingState } from '../components/ui/LoadingState';
import { EmptyState, ErrorState } from '../components/ui/States';
import { Badge } from '../components/ui/Badge';
import { Button } from '../components/ui/Button';
import { Building, ExternalLink } from 'lucide-react';

const getStatusBadge = (status) => {
  switch (status) {
    case 'Applied': return <Badge variant="default">Applied</Badge>;
    case 'Shortlisted': return <Badge variant="primary">Shortlisted</Badge>;
    case 'Interview': return <Badge variant="warning">Interview</Badge>;
    case 'Selected': return <Badge variant="success">Selected</Badge>;
    case 'Placed': return <Badge className="bg-emerald-600 text-white border-transparent">Placed</Badge>;
    case 'Rejected': return <Badge variant="error">Rejected</Badge>;
    case 'Withdrawn': return <Badge variant="secondary">Withdrawn</Badge>;
    default: return <Badge variant="default">{status}</Badge>;
  }
};

const StudentApplications = () => {
  const [applications, setApplications] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const navigate = useNavigate();

  const fetchApplications = async () => {
    try {
      setLoading(true);
      setError(null);
      const res = await client.get('/student/applications');
      setApplications(res.data);
    } catch (err) {
      setError(err.response?.data?.detail || "Failed to fetch applications.");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchApplications();
  }, []);

  if (loading) return <LoadingState message="Loading your applications..." />;

  if (error) {
    return <ErrorState title="Error Loading Applications" message={error} onRetry={fetchApplications} />;
  }

  if (applications.length === 0) {
    return (
      <div className="space-y-6 pb-8">
        <PageHeader 
          title="My Applications" 
          description="Track the jobs you've applied for and their current placement status." 
        />
        <EmptyState 
          title="You haven't applied to any jobs yet." 
          description="Visit the Job Drives section to browse active placement opportunities and submit your applications." 
          action={
            <Button onClick={() => navigate('/student/jobs')}>
              Browse Job Drives
            </Button>
          }
        />
      </div>
    );
  }

  return (
    <div className="space-y-6 pb-8">
      <PageHeader 
        title="My Applications" 
        description="Track the jobs you've applied for and their current placement status." 
      />

      {/* Desktop View (Table) */}
      <div className="hidden md:block bg-white border border-slate-200 rounded-xl shadow-sm overflow-hidden">
        <table className="min-w-full divide-y divide-slate-200">
          <thead className="bg-slate-50">
            <tr>
              <th className="px-6 py-3 text-left text-xs font-medium text-slate-500 uppercase tracking-wider">Company & Role</th>
              <th className="px-6 py-3 text-left text-xs font-medium text-slate-500 uppercase tracking-wider">Applied On</th>
              <th className="px-6 py-3 text-left text-xs font-medium text-slate-500 uppercase tracking-wider">Status</th>
            </tr>
          </thead>
          <tbody className="bg-white divide-y divide-slate-100">
            {applications.map((app) => (
              <tr key={app.application_id} className="hover:bg-slate-50 transition-colors">
                <td className="px-6 py-4">
                  <div className="flex items-center gap-3">
                    <div className="w-10 h-10 rounded-lg bg-indigo-50 flex items-center justify-center shrink-0">
                      <Building className="w-5 h-5 text-indigo-600" />
                    </div>
                    <div>
                      <div className="text-sm font-semibold text-slate-900">{app.company_name}</div>
                      <div className="text-sm text-slate-500">{app.role}</div>
                    </div>
                  </div>
                </td>
                <td className="px-6 py-4 whitespace-nowrap text-sm text-slate-600">
                  {new Date(app.applied_at).toLocaleDateString(undefined, {
                    year: 'numeric',
                    month: 'short',
                    day: 'numeric'
                  })}
                </td>
                <td className="px-6 py-4 whitespace-nowrap">
                  {getStatusBadge(app.status)}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      {/* Mobile View (Cards) */}
      <div className="md:hidden space-y-4">
        {applications.map((app) => (
          <div key={app.application_id} className="bg-white border border-slate-200 rounded-lg p-4 shadow-sm flex flex-col gap-3">
            <div className="flex justify-between items-start gap-2">
              <div>
                <h4 className="font-semibold text-slate-900">{app.company_name}</h4>
                <p className="text-sm text-slate-600">{app.role}</p>
              </div>
              <div className="shrink-0 mt-0.5">
                {getStatusBadge(app.status)}
              </div>
            </div>
            <div className="flex items-center text-xs text-slate-500">
              Applied: {new Date(app.applied_at).toLocaleDateString(undefined, {
                year: 'numeric',
                month: 'short',
                day: 'numeric'
              })}
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};

export default StudentApplications;
