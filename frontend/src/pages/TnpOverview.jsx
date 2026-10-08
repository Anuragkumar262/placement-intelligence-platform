import React, { useState, useEffect, useMemo } from 'react';
import { RefreshCcw, Users, UserCheck, AlertTriangle, UserX, Search, Info } from 'lucide-react';
import client from '../api/client';
import { PageHeader } from '../components/ui/PageHeader';
import { StatCard } from '../components/ui/StatCard';
import { LoadingState } from '../components/ui/LoadingState';
import { EmptyState, ErrorState } from '../components/ui/States';
import { Badge } from '../components/ui/Badge';
import { Modal } from '../components/ui/Modal';

const TnpOverview = () => {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  
  const [activeFilter, setActiveFilter] = useState('All');
  const [searchQuery, setSearchQuery] = useState('');
  
  const [selectedStudent, setSelectedStudent] = useState(null);

  const fetchDashboardData = async () => {
    setLoading(true);
    setError(null);
    try {
      const response = await client.get('/tnp/readiness-dashboard');
      setData(response.data);
    } catch (err) {
      if (err.response?.status === 401 || err.response?.status === 403) {
        setError('Unauthorized access. Only T&P Administrators can view this dashboard.');
      } else {
        setError(err.response?.data?.detail || 'Failed to fetch dashboard data.');
      }
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchDashboardData();
  }, []);

  const allStudentsList = useMemo(() => {
    if (!data) return [];
    return [
      ...(data.cohorts.placement_ready.students || []),
      ...(data.cohorts.at_risk_technical.students || []),
      ...(data.cohorts.attention_required.students || [])
    ];
  }, [data]);

  const filteredStudents = useMemo(() => {
    let list = allStudentsList;
    
    // Cohort filter
    if (activeFilter === 'Placement Ready') {
      list = data.cohorts.placement_ready.students || [];
    } else if (activeFilter === 'At Risk Technical') {
      list = data.cohorts.at_risk_technical.students || [];
    } else if (activeFilter === 'Attention Required') {
      list = data.cohorts.attention_required.students || [];
    }
    
    // Search filter
    if (searchQuery.trim()) {
      const q = searchQuery.toLowerCase();
      list = list.filter(s => 
        s.name.toLowerCase().includes(q) || 
        s.roll_number.toLowerCase().includes(q)
      );
    }
    
    // Sort by readiness score descending
    return list.sort((a, b) => b.readiness_score - a.readiness_score);
  }, [allStudentsList, data, activeFilter, searchQuery]);

  if (loading && !data) {
    return <LoadingState message="Loading placement readiness data..." />;
  }

  if (error && !data) {
    return <ErrorState title="Access Denied / Error" message={error} onRetry={fetchDashboardData} />;
  }
  
  const totalStudents = data?.total_students || 0;
  const placementReadyCount = data?.cohorts?.placement_ready?.count || 0;
  const atRiskCount = data?.cohorts?.at_risk_technical?.count || 0;
  const attentionReqCount = data?.cohorts?.attention_required?.count || 0;

  const placementReadyPct = totalStudents ? (placementReadyCount / totalStudents) * 100 : 0;
  const atRiskPct = totalStudents ? (atRiskCount / totalStudents) * 100 : 0;
  const attentionReqPct = totalStudents ? (attentionReqCount / totalStudents) * 100 : 0;

  const getReadinessBadge = (level) => {
    switch(level) {
      case 'Placement Ready': return <Badge variant="success">Placement Ready</Badge>;
      case 'Nearly Ready': return <Badge variant="primary">Nearly Ready</Badge>;
      case 'Needs Improvement': return <Badge variant="warning">Needs Improvement</Badge>;
      case 'At Risk': return <Badge variant="error">At Risk</Badge>;
      default: return <Badge variant="default">{level}</Badge>;
    }
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center gap-4">
        <PageHeader 
          title="Placement Intelligence Dashboard" 
          description="Monitor student placement readiness and identify those requiring attention."
        />
        <button 
          onClick={fetchDashboardData} 
          disabled={loading}
          className="inline-flex items-center gap-2 px-4 py-2 bg-white border border-slate-200 rounded-lg text-sm font-medium text-slate-700 hover:bg-slate-50 transition-colors disabled:opacity-50"
        >
          <RefreshCcw className={`w-4 h-4 ${loading ? 'animate-spin' : ''}`} />
          Refresh
        </button>
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4 sm:gap-6">
        <StatCard title="Total Students" value={totalStudents} icon={Users} />
        <StatCard title="Placement Ready" value={placementReadyCount} icon={UserCheck} />
        <StatCard title="At Risk Technical" value={atRiskCount} icon={AlertTriangle} />
        <StatCard title="Attention Required" value={attentionReqCount} icon={UserX} />
      </div>

      {/* Distribution Bar */}
      {totalStudents > 0 && (
        <div className="bg-white p-6 rounded-xl border border-slate-200 shadow-sm">
          <h3 className="text-sm font-semibold text-slate-900 mb-4">Readiness Distribution</h3>
          <div className="flex w-full h-4 rounded-full overflow-hidden mb-2 bg-slate-100">
            <div className="bg-emerald-500 h-full transition-all" style={{ width: `${placementReadyPct}%` }} title={`Placement Ready: ${placementReadyCount}`} />
            <div className="bg-amber-500 h-full transition-all" style={{ width: `${atRiskPct}%` }} title={`At Risk Technical: ${atRiskCount}`} />
            <div className="bg-rose-500 h-full transition-all" style={{ width: `${attentionReqPct}%` }} title={`Attention Required: ${attentionReqCount}`} />
          </div>
          <div className="flex justify-between text-xs text-slate-500">
            <span className="flex items-center gap-1.5"><span className="w-2 h-2 rounded-full bg-emerald-500"></span> Placement Ready ({placementReadyPct.toFixed(1)}%)</span>
            <span className="flex items-center gap-1.5"><span className="w-2 h-2 rounded-full bg-amber-500"></span> At Risk Technical ({atRiskPct.toFixed(1)}%)</span>
            <span className="flex items-center gap-1.5"><span className="w-2 h-2 rounded-full bg-rose-500"></span> Attention Required ({attentionReqPct.toFixed(1)}%)</span>
          </div>
        </div>
      )}

      {/* Filters and Search */}
      <div className="flex flex-col lg:flex-row justify-between gap-4">
        <div className="flex flex-wrap gap-2">
          {['All', 'Placement Ready', 'At Risk Technical', 'Attention Required'].map(filter => (
            <button
              key={filter}
              onClick={() => setActiveFilter(filter)}
              className={`px-4 py-2 text-sm font-medium rounded-lg transition-colors ${
                activeFilter === filter 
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
            className="block w-full pl-10 pr-3 py-2 border border-slate-200 rounded-lg leading-5 bg-white placeholder-slate-400 focus:outline-none focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500 sm:text-sm transition-colors"
            placeholder="Search by name or roll number..."
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
          />
        </div>
      </div>

      {/* Cohort Table */}
      <div className="bg-white border border-slate-200 rounded-xl shadow-sm overflow-hidden">
        <div className="overflow-x-auto">
          {totalStudents === 0 ? (
            <EmptyState 
              title="No students found" 
              description="There are no students in the T&P system yet." 
            />
          ) : filteredStudents.length === 0 ? (
            <div className="p-8 text-center text-slate-500">No students match your filters.</div>
          ) : (
            <table className="min-w-full divide-y divide-slate-200">
              <thead className="bg-slate-50">
                <tr>
                  <th className="px-6 py-3 text-left text-xs font-medium text-slate-500 uppercase tracking-wider">Student</th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-slate-500 uppercase tracking-wider">Verification</th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-slate-500 uppercase tracking-wider">CGPA</th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-slate-500 uppercase tracking-wider">Test Score</th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-slate-500 uppercase tracking-wider">Skills</th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-slate-500 uppercase tracking-wider">Readiness</th>
                  <th className="px-6 py-3 text-right text-xs font-medium text-slate-500 uppercase tracking-wider">Score</th>
                </tr>
              </thead>
              <tbody className="bg-white divide-y divide-slate-100">
                {filteredStudents.map(student => (
                  <tr 
                    key={student.roll_number} 
                    className="hover:bg-slate-50 cursor-pointer transition-colors"
                    onClick={() => setSelectedStudent(student)}
                  >
                    <td className="px-6 py-4 whitespace-nowrap">
                      <div className="text-sm font-medium text-slate-900">{student.name}</div>
                      <div className="text-sm text-slate-500">{student.roll_number}</div>
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap">
                      {student.verified ? (
                        <Badge variant="success">Verified</Badge>
                      ) : (
                        <Badge variant="error">Unverified</Badge>
                      )}
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-sm text-slate-700">
                      {student.cgpa.toFixed(2)}
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-sm text-slate-700">
                      {student.avg_test_score.toFixed(1)}%
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-sm text-slate-700">
                      {student.score_breakdown?.skill_coverage_percentage?.toFixed(1) || 0}%
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap">
                      {getReadinessBadge(student.readiness_level)}
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-sm font-medium text-slate-900 text-right">
                      {student.readiness_score.toFixed(1)}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}
        </div>
      </div>

      {/* Score Breakdown Modal */}
      <Modal 
        isOpen={!!selectedStudent} 
        onClose={() => setSelectedStudent(null)}
        title="Readiness Score Breakdown"
      >
        {selectedStudent && (
          <div className="space-y-6">
            <div className="flex items-center justify-between pb-4 border-b border-slate-100">
              <div>
                <h4 className="font-semibold text-slate-900">{selectedStudent.name}</h4>
                <p className="text-sm text-slate-500">{selectedStudent.roll_number}</p>
              </div>
              <div className="text-right">
                <div className="text-2xl font-bold text-indigo-600">{selectedStudent.readiness_score.toFixed(1)}</div>
                <div className="mt-1">{getReadinessBadge(selectedStudent.readiness_level)}</div>
              </div>
            </div>

            <div className="bg-slate-50 p-4 rounded-lg space-y-4">
              <div className="flex items-center gap-2 text-sm font-medium text-slate-700 mb-2">
                <Info className="w-4 h-4 text-indigo-500" />
                Score Composition (Max 100)
              </div>
              
              <div className="space-y-3">
                {/* CGPA Bar */}
                <div>
                  <div className="flex justify-between text-xs font-medium text-slate-600 mb-1">
                    <span>Academic Performance (Max 30)</span>
                    <span>{selectedStudent.score_breakdown.cgpa_score.toFixed(1)} pts</span>
                  </div>
                  <div className="w-full bg-slate-200 rounded-full h-2">
                    <div className="bg-indigo-500 h-2 rounded-full" style={{ width: `${(selectedStudent.score_breakdown.cgpa_score / 30) * 100}%` }}></div>
                  </div>
                </div>

                {/* Tests Bar */}
                <div>
                  <div className="flex justify-between text-xs font-medium text-slate-600 mb-1">
                    <span>Aptitude & Tests (Max 30)</span>
                    <span>{selectedStudent.score_breakdown.test_score.toFixed(1)} pts</span>
                  </div>
                  <div className="w-full bg-slate-200 rounded-full h-2">
                    <div className="bg-violet-500 h-2 rounded-full" style={{ width: `${(selectedStudent.score_breakdown.test_score / 30) * 100}%` }}></div>
                  </div>
                </div>

                {/* Skills Bar */}
                <div>
                  <div className="flex justify-between text-xs font-medium text-slate-600 mb-1">
                    <span>Technical Skill Match (Max 40)</span>
                    <span>{selectedStudent.score_breakdown.skill_score.toFixed(1)} pts</span>
                  </div>
                  <div className="w-full bg-slate-200 rounded-full h-2">
                    <div className="bg-emerald-500 h-2 rounded-full" style={{ width: `${(selectedStudent.score_breakdown.skill_score / 40) * 100}%` }}></div>
                  </div>
                </div>
              </div>
            </div>

            <div className="text-sm text-slate-600">
              <p className="mb-2"><strong>Skill Coverage:</strong> {selectedStudent.score_breakdown.skill_coverage_percentage.toFixed(1)}% of required canonical skills are met across available job drives.</p>
              <p><strong>Verification:</strong> {selectedStudent.verified ? "Profile officially verified by T&P." : "Profile pending official verification (Caps score impact)."}</p>
            </div>
          </div>
        )}
      </Modal>
    </div>
  );
};

export default TnpOverview;
