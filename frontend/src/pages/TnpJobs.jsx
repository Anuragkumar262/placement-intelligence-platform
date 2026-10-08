import React, { useState, useEffect, useMemo } from 'react';
import { Plus, Search, Briefcase, CheckCircle, XCircle, Users, ExternalLink, Calendar, ChevronRight } from 'lucide-react';
import client from '../api/client';
import { PageHeader } from '../components/ui/PageHeader';
import { StatCard } from '../components/ui/StatCard';
import { LoadingState } from '../components/ui/LoadingState';
import { EmptyState, ErrorState } from '../components/ui/States';
import { Badge } from '../components/ui/Badge';
import { Modal } from '../components/ui/Modal';

const validTransitions = {
  "Applied": ["Shortlisted", "Rejected", "Withdrawn"],
  "Shortlisted": ["Interview", "Rejected", "Withdrawn"],
  "Interview": ["Selected", "Rejected", "Withdrawn"],
  "Selected": ["Placed", "Rejected"],
  "Placed": ["Rejected"],
  "Rejected": [],
  "Withdrawn": []
};

const getStatusBadge = (status) => {
  switch (status) {
    case 'Applied': return <Badge variant="default">Applied</Badge>;
    case 'Shortlisted': return <Badge variant="primary">Shortlisted</Badge>;
    case 'Interview': return <Badge variant="warning">Interview</Badge>;
    case 'Selected': return <Badge variant="success">Selected</Badge>;
    case 'Placed': return <Badge className="bg-emerald-600 text-white border-transparent hover:bg-emerald-700">Placed</Badge>;
    case 'Rejected': return <Badge variant="error">Rejected</Badge>;
    case 'Withdrawn': return <Badge variant="secondary">Withdrawn</Badge>;
    default: return <Badge variant="default">{status}</Badge>;
  }
};

const getWindowStatus = (openAt, deadline) => {
  if (!openAt && !deadline) return { label: 'Open', color: 'text-emerald-600' };
  
  const now = new Date();
  const openDate = openAt ? new Date(openAt) : null;
  const deadlineDate = deadline ? new Date(deadline) : null;

  if (openDate && now < openDate) {
    return { label: 'Not opened', color: 'text-slate-500' };
  }
  if (deadlineDate && now > deadlineDate) {
    return { label: 'Deadline passed', color: 'text-rose-600' };
  }
  return { label: 'Open', color: 'text-emerald-600' };
};

const TnpJobs = () => {
  const [jobs, setJobs] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  // Filters
  const [searchQuery, setSearchQuery] = useState('');
  const [statusFilter, setStatusFilter] = useState('All');

  // Modals state
  const [isCreateModalOpen, setIsCreateModalOpen] = useState(false);
  const [selectedJobDetails, setSelectedJobDetails] = useState(null);
  
  // Applicants state
  const [isApplicantsModalOpen, setIsApplicantsModalOpen] = useState(false);
  const [selectedJobForApplicants, setSelectedJobForApplicants] = useState(null);
  const [applicants, setApplicants] = useState([]);
  const [applicantsLoading, setApplicantsLoading] = useState(false);
  const [applicantsError, setApplicantsError] = useState(null);

  // Create Job Form
  const [createForm, setCreateForm] = useState({
    company_name: '',
    role: '',
    jd_text: '',
    cgpa_cutoff: '',
    application_open_at: '',
    application_deadline: '',
    is_active: true
  });
  const [createLoading, setCreateLoading] = useState(false);
  const [createError, setCreateError] = useState(null);
  const [statusUpdating, setStatusUpdating] = useState(null); // track application_id being updated

  const fetchJobs = async () => {
    setLoading(true);
    setError(null);
    try {
      const res = await client.get('/tnp/jobs');
      setJobs(res.data);
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to fetch jobs.');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchJobs();
  }, []);

  const filteredJobs = useMemo(() => {
    let list = jobs;
    if (statusFilter === 'Active') list = list.filter(j => j.is_active);
    if (statusFilter === 'Inactive') list = list.filter(j => !j.is_active);
    
    if (searchQuery.trim()) {
      const q = searchQuery.toLowerCase();
      list = list.filter(j => 
        j.company_name.toLowerCase().includes(q) || 
        j.role.toLowerCase().includes(q)
      );
    }
    return list;
  }, [jobs, statusFilter, searchQuery]);

  const totalDrives = jobs.length;
  const activeDrives = jobs.filter(j => j.is_active).length;
  const inactiveDrives = totalDrives - activeDrives;

  const handleCreateJob = async (e) => {
    e.preventDefault();
    setCreateError(null);

    // Validation
    if (!createForm.company_name || !createForm.role || !createForm.jd_text || createForm.cgpa_cutoff === '') {
      setCreateError('Please fill in all required fields.');
      return;
    }

    const cgpa = parseFloat(createForm.cgpa_cutoff);
    if (isNaN(cgpa) || cgpa < 0 || cgpa > 10) {
      setCreateError('CGPA must be a number between 0 and 10.');
      return;
    }

    if (createForm.application_open_at && createForm.application_deadline) {
      if (new Date(createForm.application_open_at) >= new Date(createForm.application_deadline)) {
        setCreateError('Deadline must be after the opening time.');
        return;
      }
    }

    setCreateLoading(true);
    try {
      const payload = {
        company_name: createForm.company_name,
        role: createForm.role,
        jd_text: createForm.jd_text,
        cgpa_cutoff: cgpa,
        is_active: createForm.is_active,
        application_open_at: createForm.application_open_at ? new Date(createForm.application_open_at).toISOString() : null,
        application_deadline: createForm.application_deadline ? new Date(createForm.application_deadline).toISOString() : null
      };

      await client.post('/jobs/create', payload);
      setIsCreateModalOpen(false);
      setCreateForm({
        company_name: '',
        role: '',
        jd_text: '',
        cgpa_cutoff: '',
        application_open_at: '',
        application_deadline: '',
        is_active: true
      });
      fetchJobs();
    } catch (err) {
      setCreateError(err.response?.data?.detail || 'Failed to create job.');
    } finally {
      setCreateLoading(false);
    }
  };

  const openApplicants = async (job) => {
    setSelectedJobForApplicants(job);
    setIsApplicantsModalOpen(true);
    setApplicantsLoading(true);
    setApplicantsError(null);
    setApplicants([]);

    try {
      const res = await client.get(`/tnp/jobs/${job.id}/applicants`);
      // Sort by applied_at descending
      const sorted = res.data.sort((a, b) => new Date(b.applied_at) - new Date(a.applied_at));
      setApplicants(sorted);
    } catch (err) {
      setApplicantsError(err.response?.data?.detail || 'Failed to fetch applicants.');
    } finally {
      setApplicantsLoading(false);
    }
  };

  const updateStatus = async (applicationId, newStatus) => {
    setStatusUpdating(applicationId);
    try {
      await client.put(`/tnp/applications/${applicationId}/status`, { status: newStatus });
      // Update local state
      setApplicants(prev => prev.map(app => 
        app.application_id === applicationId 
          ? { ...app, status: newStatus, updated_at: new Date().toISOString() } 
          : app
      ));
    } catch (err) {
      alert(err.response?.data?.detail || 'Failed to update status.');
    } finally {
      setStatusUpdating(null);
    }
  };

  if (loading && jobs.length === 0) {
    return <LoadingState message="Loading placement drives..." />;
  }

  if (error && jobs.length === 0) {
    return <ErrorState title="Access Denied / Error" message={error} onRetry={fetchJobs} />;
  }

  return (
    <div className="space-y-6 pb-12">
      {/* Header */}
      <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center gap-4">
        <PageHeader 
          title="Jobs & Placement Drives" 
          description="Create, monitor, and manage placement drives and applicants."
        />
        <button 
          onClick={() => setIsCreateModalOpen(true)}
          className="inline-flex items-center gap-2 px-4 py-2 bg-indigo-600 text-white rounded-lg text-sm font-medium hover:bg-indigo-700 transition-colors shadow-sm"
        >
          <Plus className="w-4 h-4" />
          Create Job
        </button>
      </div>

      {/* Summary Cards */}
      <div className="grid grid-cols-1 sm:grid-cols-3 gap-4 sm:gap-6">
        <StatCard title="Total Drives" value={totalDrives} icon={Briefcase} />
        <StatCard title="Active Drives" value={activeDrives} icon={CheckCircle} />
        <StatCard title="Inactive Drives" value={inactiveDrives} icon={XCircle} />
      </div>

      {/* Filters */}
      <div className="flex flex-col lg:flex-row justify-between gap-4">
        <div className="flex flex-wrap gap-2">
          {['All', 'Active', 'Inactive'].map(filter => (
            <button
              key={filter}
              onClick={() => setStatusFilter(filter)}
              className={`px-4 py-2 text-sm font-medium rounded-lg transition-colors ${
                statusFilter === filter 
                  ? 'bg-indigo-600 text-white shadow-sm' 
                  : 'bg-white text-slate-600 border border-slate-200 hover:bg-slate-50'
              }`}
            >
              {filter}
            </button>
          ))}
        </div>
        <div className="relative max-w-sm w-full">
          <div className="absolute inset-y-0 left-0 pl-3 flex items-center pointer-events-none">
            <Search className="h-4 w-4 text-slate-400" />
          </div>
          <input
            type="text"
            className="block w-full pl-10 pr-3 py-2 border border-slate-200 rounded-lg bg-white placeholder-slate-400 focus:outline-none focus:ring-2 focus:ring-indigo-500 sm:text-sm"
            placeholder="Search company or role..."
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
          />
        </div>
      </div>

      {/* Jobs Table */}
      <div className="bg-white border border-slate-200 rounded-xl shadow-sm overflow-hidden">
        <div className="overflow-x-auto">
          {jobs.length === 0 ? (
            <EmptyState title="No placement drives found" description="Create a new job drive to get started." />
          ) : filteredJobs.length === 0 ? (
            <div className="p-8 text-center text-slate-500">No jobs match your filters.</div>
          ) : (
            <table className="min-w-full divide-y divide-slate-200">
              <thead className="bg-slate-50">
                <tr>
                  <th className="px-6 py-3 text-left text-xs font-medium text-slate-500 uppercase">Company & Role</th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-slate-500 uppercase">CGPA Cutoff</th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-slate-500 uppercase">Window</th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-slate-500 uppercase">Status</th>
                  <th className="px-6 py-3 text-right text-xs font-medium text-slate-500 uppercase">Actions</th>
                </tr>
              </thead>
              <tbody className="bg-white divide-y divide-slate-100">
                {filteredJobs.map(job => {
                  const windowInfo = getWindowStatus(job.application_open_at, job.application_deadline);
                  return (
                    <tr key={job.id} className="hover:bg-slate-50 transition-colors">
                      <td 
                        className="px-6 py-4 cursor-pointer"
                        onClick={() => setSelectedJobDetails(job)}
                      >
                        <div className="text-sm font-semibold text-slate-900 flex items-center gap-2">
                          {job.company_name}
                          <ExternalLink className="w-3 h-3 text-slate-400" />
                        </div>
                        <div className="text-sm text-slate-500">{job.role}</div>
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap text-sm font-medium text-slate-700">
                        {job.cgpa_cutoff.toFixed(2)}
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap">
                        <div className={`text-sm font-medium ${windowInfo.color}`}>{windowInfo.label}</div>
                        {(job.application_open_at || job.application_deadline) && (
                          <div className="text-xs text-slate-500 mt-0.5 flex items-center gap-1">
                            <Calendar className="w-3 h-3" />
                            {job.application_deadline ? new Date(job.application_deadline).toLocaleDateString() : 'No deadline'}
                          </div>
                        )}
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap">
                        {job.is_active ? <Badge variant="success">Active</Badge> : <Badge variant="error">Inactive</Badge>}
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap text-right">
                        <button
                          onClick={() => openApplicants(job)}
                          className="inline-flex items-center gap-1.5 px-3 py-1.5 bg-indigo-50 text-indigo-700 rounded-md text-sm font-medium hover:bg-indigo-100 transition-colors"
                        >
                          <Users className="w-4 h-4" />
                          Applicants
                        </button>
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          )}
        </div>
      </div>

      {/* Create Job Modal */}
      <Modal isOpen={isCreateModalOpen} onClose={() => setIsCreateModalOpen(false)} title="Create Placement Drive">
        <form onSubmit={handleCreateJob} className="space-y-4">
          {createError && (
            <div className="p-3 bg-rose-50 text-rose-700 rounded-md text-sm border border-rose-100">
              {createError}
            </div>
          )}
          
          <div>
            <label className="block text-sm font-medium text-slate-700 mb-1">Company Name *</label>
            <input 
              type="text" required 
              className="w-full px-3 py-2 border border-slate-300 rounded-md focus:outline-none focus:ring-2 focus:ring-indigo-500"
              value={createForm.company_name} onChange={e => setCreateForm({...createForm, company_name: e.target.value})} 
            />
          </div>
          <div>
            <label className="block text-sm font-medium text-slate-700 mb-1">Role *</label>
            <input 
              type="text" required 
              className="w-full px-3 py-2 border border-slate-300 rounded-md focus:outline-none focus:ring-2 focus:ring-indigo-500"
              value={createForm.role} onChange={e => setCreateForm({...createForm, role: e.target.value})} 
            />
          </div>
          <div>
            <label className="block text-sm font-medium text-slate-700 mb-1">CGPA Cutoff *</label>
            <input 
              type="number" step="0.01" min="0" max="10" required 
              className="w-full px-3 py-2 border border-slate-300 rounded-md focus:outline-none focus:ring-2 focus:ring-indigo-500"
              value={createForm.cgpa_cutoff} onChange={e => setCreateForm({...createForm, cgpa_cutoff: e.target.value})} 
            />
          </div>
          <div>
            <label className="block text-sm font-medium text-slate-700 mb-1">Job Description *</label>
            <textarea 
              required rows={4}
              className="w-full px-3 py-2 border border-slate-300 rounded-md focus:outline-none focus:ring-2 focus:ring-indigo-500"
              value={createForm.jd_text} onChange={e => setCreateForm({...createForm, jd_text: e.target.value})} 
            />
          </div>
          <div className="grid grid-cols-2 gap-4">
            <div>
              <label className="block text-sm font-medium text-slate-700 mb-1">Open Date (Optional)</label>
              <input 
                type="datetime-local" 
                className="w-full px-3 py-2 border border-slate-300 rounded-md focus:outline-none focus:ring-2 focus:ring-indigo-500 text-sm"
                value={createForm.application_open_at} onChange={e => setCreateForm({...createForm, application_open_at: e.target.value})} 
              />
            </div>
            <div>
              <label className="block text-sm font-medium text-slate-700 mb-1">Deadline (Optional)</label>
              <input 
                type="datetime-local" 
                className="w-full px-3 py-2 border border-slate-300 rounded-md focus:outline-none focus:ring-2 focus:ring-indigo-500 text-sm"
                value={createForm.application_deadline} onChange={e => setCreateForm({...createForm, application_deadline: e.target.value})} 
              />
            </div>
          </div>
          <div className="flex items-center gap-2 mt-4">
            <input 
              type="checkbox" id="isActive"
              checked={createForm.is_active} onChange={e => setCreateForm({...createForm, is_active: e.target.checked})} 
            />
            <label htmlFor="isActive" className="text-sm text-slate-700">Active (Visible to eligible students)</label>
          </div>
          
          <div className="pt-4 flex justify-end gap-3">
            <button type="button" onClick={() => setIsCreateModalOpen(false)} className="px-4 py-2 text-sm text-slate-600 hover:bg-slate-100 rounded-md transition-colors">Cancel</button>
            <button type="submit" disabled={createLoading} className="px-4 py-2 bg-indigo-600 text-white text-sm font-medium rounded-md hover:bg-indigo-700 disabled:opacity-50 flex items-center gap-2">
              {createLoading && <div className="w-4 h-4 border-2 border-white border-t-transparent rounded-full animate-spin" />}
              Create Job
            </button>
          </div>
        </form>
      </Modal>

      {/* Job Details Modal */}
      <Modal isOpen={!!selectedJobDetails} onClose={() => setSelectedJobDetails(null)} title="Job Details">
        {selectedJobDetails && (
          <div className="space-y-4">
            <div>
              <h4 className="text-lg font-bold text-slate-900">{selectedJobDetails.company_name}</h4>
              <p className="text-indigo-600 font-medium">{selectedJobDetails.role}</p>
            </div>
            <div className="grid grid-cols-2 gap-4 bg-slate-50 p-4 rounded-lg">
              <div>
                <span className="block text-xs text-slate-500 mb-1">CGPA Cutoff</span>
                <span className="font-semibold text-slate-700">{selectedJobDetails.cgpa_cutoff.toFixed(2)}</span>
              </div>
              <div>
                <span className="block text-xs text-slate-500 mb-1">Status</span>
                {selectedJobDetails.is_active ? <Badge variant="success">Active</Badge> : <Badge variant="error">Inactive</Badge>}
              </div>
              <div>
                <span className="block text-xs text-slate-500 mb-1">Opens At</span>
                <span className="text-sm font-medium">{selectedJobDetails.application_open_at ? new Date(selectedJobDetails.application_open_at).toLocaleString() : '-'}</span>
              </div>
              <div>
                <span className="block text-xs text-slate-500 mb-1">Deadline</span>
                <span className="text-sm font-medium">{selectedJobDetails.application_deadline ? new Date(selectedJobDetails.application_deadline).toLocaleString() : '-'}</span>
              </div>
            </div>
            <div>
              <h5 className="font-medium text-slate-900 mb-2 border-b pb-1">Description</h5>
              <div className="text-sm text-slate-600 whitespace-pre-wrap leading-relaxed max-h-64 overflow-y-auto pr-2">
                {selectedJobDetails.jd_text}
              </div>
            </div>
          </div>
        )}
      </Modal>

      {/* Applicants Modal */}
      <Modal 
        isOpen={isApplicantsModalOpen} 
        onClose={() => setIsApplicantsModalOpen(false)} 
        title={`Applicants - ${selectedJobForApplicants?.company_name}`}
        className="max-w-4xl"
      >
        {applicantsLoading ? (
          <LoadingState message="Fetching applicants..." />
        ) : applicantsError ? (
          <ErrorState message={applicantsError} onRetry={() => openApplicants(selectedJobForApplicants)} />
        ) : applicants.length === 0 ? (
          <EmptyState title="No applicants yet" description="No students have applied for this job drive." />
        ) : (
          <div className="overflow-x-auto">
            <table className="min-w-full divide-y divide-slate-200 mt-2">
              <thead className="bg-slate-50">
                <tr>
                  <th className="px-4 py-3 text-left text-xs font-medium text-slate-500 uppercase">Student</th>
                  <th className="px-4 py-3 text-left text-xs font-medium text-slate-500 uppercase">CGPA / Branch</th>
                  <th className="px-4 py-3 text-left text-xs font-medium text-slate-500 uppercase">Applied</th>
                  <th className="px-4 py-3 text-left text-xs font-medium text-slate-500 uppercase">Status</th>
                  <th className="px-4 py-3 text-right text-xs font-medium text-slate-500 uppercase">Update</th>
                </tr>
              </thead>
              <tbody className="bg-white divide-y divide-slate-100">
                {applicants.map(app => {
                  const availableTransitions = validTransitions[app.status] || [];
                  return (
                    <tr key={app.application_id}>
                      <td className="px-4 py-3 whitespace-nowrap">
                        <div className="text-sm font-medium text-slate-900">{app.student_name}</div>
                        <div className="text-xs text-slate-500">{app.roll_number}</div>
                      </td>
                      <td className="px-4 py-3 whitespace-nowrap">
                        <div className="text-sm text-slate-900">{app.cgpa.toFixed(2)}</div>
                        <div className="text-xs text-slate-500">{app.branch}</div>
                      </td>
                      <td className="px-4 py-3 whitespace-nowrap text-sm text-slate-500">
                        {new Date(app.applied_at).toLocaleDateString()}
                      </td>
                      <td className="px-4 py-3 whitespace-nowrap">
                        {getStatusBadge(app.status)}
                      </td>
                      <td className="px-4 py-3 whitespace-nowrap text-right">
                        <select
                          className="text-sm border border-slate-300 rounded-md py-1 pl-2 pr-6 focus:outline-none focus:ring-2 focus:ring-indigo-500 disabled:opacity-50"
                          value=""
                          onChange={(e) => {
                            if (e.target.value) updateStatus(app.application_id, e.target.value);
                          }}
                          disabled={statusUpdating === app.application_id || availableTransitions.length === 0}
                        >
                          <option value="" disabled>Change Status</option>
                          {availableTransitions.map(t => (
                            <option key={t} value={t}>{t}</option>
                          ))}
                        </select>
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        )}
      </Modal>
    </div>
  );
};

export default TnpJobs;
