import React, { useState, useEffect, useMemo } from 'react';
import { Users, AlertTriangle, ShieldAlert, GraduationCap, Search, Info, Loader2, UserPlus } from 'lucide-react';
import client from '../api/client';
import { PageHeader } from '../components/ui/PageHeader';
import { StatCard } from '../components/ui/StatCard';
import { LoadingState } from '../components/ui/LoadingState';
import { EmptyState, ErrorState } from '../components/ui/States';
import { Badge } from '../components/ui/Badge';
import { Button } from '../components/ui/Button';
import { Modal } from '../components/ui/Modal';
import { LinkStudentModal } from '../components/LinkStudentModal';

const getReadinessBadge = (level) => {
  switch (level) {
    case 'Placement Ready': return <Badge variant="success">Placement Ready</Badge>;
    case 'At Risk (Technical)': return <Badge variant="warning">At Risk (Technical)</Badge>;
    case 'Attention Required': return <Badge variant="error">Attention Required</Badge>;
    default: return <Badge variant="secondary">{level}</Badge>;
  }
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

const TnpOverview = () => {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  const [searchQuery, setSearchQuery] = useState('');
  const [cohortFilter, setCohortFilter] = useState('All');

  // Modal State
  const [selectedStudent, setSelectedStudent] = useState(null);
  const [activeTab, setActiveTab] = useState('Readiness');
  const [studentDetails, setStudentDetails] = useState(null);
  const [detailsLoading, setDetailsLoading] = useState(false);
  const [detailsError, setDetailsError] = useState(null);

  // Link Account Modal State
  const [isLinkModalOpen, setIsLinkModalOpen] = useState(false);
  const [linkModalRoll, setLinkModalRoll] = useState('');
  const [linkedRollNumbers, setLinkedRollNumbers] = useState(() => new Set());
  const [verifyingRoll, setVerifyingRoll] = useState(null);

  const fetchData = async () => {
    try {
      const response = await client.get('/tnp/readiness-dashboard');
      setData(response.data);
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to fetch readiness dashboard.');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchData();
  }, []);

  const handleToggleVerify = async (rollNumber, newStatus) => {
    setVerifyingRoll(rollNumber);
    try {
      await client.put(`/tnp/students/${rollNumber}/verify?verified=${newStatus}`);
      if (selectedStudent && selectedStudent.roll_number === rollNumber) {
        setSelectedStudent({ ...selectedStudent, verified: newStatus });
      }
      await fetchData();
    } catch (err) {
      alert(err.response?.data?.detail || "Failed to update verification status.");
    } finally {
      setVerifyingRoll(null);
    }
  };

  const fetchStudentDetails = async (rollNumber) => {
    setDetailsLoading(true);
    setDetailsError(null);
    try {
      const response = await client.get(`/tnp/students/${rollNumber}`);
      setStudentDetails(response.data);
    } catch (err) {
      setDetailsError(err.response?.data?.detail || 'Failed to fetch student details.');
    } finally {
      setDetailsLoading(false);
    }
  };

  const handleStudentClick = (student) => {
    setSelectedStudent(student);
    setActiveTab('Readiness');
    setStudentDetails(null);
    fetchStudentDetails(student.roll_number);
  };

  const allStudentsList = useMemo(() => {
    if (!data) return [];
    let list = [];
    if (data.cohorts.placement_ready) list = [...list, ...data.cohorts.placement_ready.students];
    if (data.cohorts.at_risk_technical) list = [...list, ...data.cohorts.at_risk_technical.students];
    if (data.cohorts.attention_required) list = [...list, ...data.cohorts.attention_required.students];
    return list;
  }, [data]);

  const filteredStudents = useMemo(() => {
    let list = allStudentsList;
    if (cohortFilter !== 'All') {
      list = list.filter(s => s.readiness_level === cohortFilter);
    }
    if (searchQuery.trim()) {
      const q = searchQuery.toLowerCase();
      list = list.filter(s => 
        s.name.toLowerCase().includes(q) || 
        s.roll_number.toLowerCase().includes(q)
      );
    }
    // Sort descending by readiness score
    return list.sort((a, b) => b.readiness_score - a.readiness_score);
  }, [allStudentsList, cohortFilter, searchQuery]);

  if (loading) return <LoadingState message="Analyzing placement readiness..." />;
  if (error) return <ErrorState title="Access Denied" message={error} onRetry={fetchData} />;
  if (!data) return null;

  const totalStudents = data.total_students;
  const readyCount = data.cohorts.placement_ready?.count || 0;
  const riskCount = data.cohorts.at_risk_technical?.count || 0;
  const attentionCount = data.cohorts.attention_required?.count || 0;

  const readyPct = totalStudents ? (readyCount / totalStudents) * 100 : 0;
  const riskPct = totalStudents ? (riskCount / totalStudents) * 100 : 0;
  const attPct = totalStudents ? (attentionCount / totalStudents) * 100 : 0;

  const isSelectedStudentLinked = Boolean(
    studentDetails?.is_linked ??
    selectedStudent?.is_linked ??
    (selectedStudent && linkedRollNumbers.has(selectedStudent.roll_number))
  );

  return (
    <div className="space-y-6 pb-12">
      <PageHeader
        title="TNP Dashboard Overview"
        description="Comprehensive view of batch placement readiness, cohort analysis, and skill gaps."
        actions={
          <Button
            onClick={() => {
              setLinkModalRoll('');
              setIsLinkModalOpen(true);
            }}
          >
            <UserPlus className="w-4 h-4 mr-2" />
            Link Student Account
          </Button>
        }
      />

      {/* Top Stat Cards */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        <StatCard title="Total Students" value={totalStudents} icon={Users} />
        <StatCard title="Placement Ready" value={readyCount} icon={GraduationCap} />
        <StatCard title="At Risk (Technical)" value={riskCount} icon={AlertTriangle} />
        <StatCard title="Attention Required" value={attentionCount} icon={ShieldAlert} />
      </div>

      {/* Readiness Distribution Bar */}
      <div className="bg-white p-6 rounded-xl border border-slate-200 shadow-sm">
        <h3 className="text-sm font-semibold text-slate-900 mb-4">Readiness Distribution</h3>
        <div className="w-full h-4 flex rounded-full overflow-hidden bg-slate-100">
          <div className="bg-emerald-500 transition-all duration-500" style={{ width: `${readyPct}%` }} title="Placement Ready" />
          <div className="bg-amber-500 transition-all duration-500" style={{ width: `${riskPct}%` }} title="At Risk (Technical)" />
          <div className="bg-rose-500 transition-all duration-500" style={{ width: `${attPct}%` }} title="Attention Required" />
        </div>
        <div className="flex gap-6 mt-4 text-xs font-medium text-slate-600 justify-center sm:justify-start">
          <div className="flex items-center gap-2"><span className="w-3 h-3 rounded-full bg-emerald-500"></span>Ready ({readyPct.toFixed(1)}%)</div>
          <div className="flex items-center gap-2"><span className="w-3 h-3 rounded-full bg-amber-500"></span>At Risk ({riskPct.toFixed(1)}%)</div>
          <div className="flex items-center gap-2"><span className="w-3 h-3 rounded-full bg-rose-500"></span>Attention ({attPct.toFixed(1)}%)</div>
        </div>
      </div>

      {/* Filters and Search */}
      <div className="flex flex-col lg:flex-row justify-between gap-4">
        <div className="flex flex-wrap gap-2">
          {['All', 'Placement Ready', 'At Risk (Technical)', 'Attention Required'].map(filter => (
            <button
              key={filter}
              onClick={() => setCohortFilter(filter)}
              className={`px-4 py-2 text-sm font-medium rounded-lg transition-colors ${
                cohortFilter === filter 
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
                    onClick={() => handleStudentClick(student)}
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

      {/* Student Detail Modal */}
      <Modal 
        isOpen={!!selectedStudent} 
        onClose={() => setSelectedStudent(null)}
        title="Student Details"
        className="max-w-4xl"
      >
        {selectedStudent && (
          <div className="flex flex-col h-full max-h-[80vh]">
            <div className="flex items-center justify-between pb-4 border-b border-slate-100 shrink-0">
              <div>
                <h4 className="text-lg font-bold text-slate-900">{selectedStudent.name}</h4>
                <div className="flex items-center gap-3 mt-1 text-sm text-slate-500">
                  <span>{selectedStudent.roll_number}</span>
                  {studentDetails && (
                    <>
                      <span>•</span>
                      <span>{studentDetails.branch}</span>
                    </>
                  )}
                </div>
              </div>
              <div className="text-right">
                <div className="text-2xl font-bold text-indigo-600">{selectedStudent.readiness_score.toFixed(1)}</div>
                <div className="mt-1">{getReadinessBadge(selectedStudent.readiness_level)}</div>
              </div>
            </div>

            {/* Tabs */}
            <div className="flex border-b border-slate-200 mt-2 shrink-0 overflow-x-auto">
              {['Readiness', 'Skills', 'Tests', 'Applications'].map(tab => (
                <button
                  key={tab}
                  onClick={() => setActiveTab(tab)}
                  className={`py-3 px-4 text-sm font-medium border-b-2 whitespace-nowrap ${
                    activeTab === tab 
                      ? 'border-indigo-500 text-indigo-600' 
                      : 'border-transparent text-slate-500 hover:text-slate-700 hover:border-slate-300'
                  }`}
                >
                  {tab}
                </button>
              ))}
            </div>

            {/* Tab Content */}
            <div className="py-4 overflow-y-auto min-h-[300px]">
              {/* Readiness Tab (Always available instantly from dashboard data) */}
              {activeTab === 'Readiness' && (
                <div className="space-y-6">
                  <div className="bg-slate-50 p-4 rounded-lg space-y-4">
                    <div className="flex items-center gap-2 text-sm font-medium text-slate-700 mb-2">
                      <Info className="w-4 h-4 text-indigo-500" />
                      Score Composition (Max 100)
                    </div>
                    
                    <div className="space-y-4">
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

                  <div className="text-sm text-slate-600 space-y-2">
                    <p><strong>CGPA:</strong> {selectedStudent.cgpa.toFixed(2)}</p>
                    <p><strong>Skill Coverage:</strong> {selectedStudent.score_breakdown.skill_coverage_percentage.toFixed(1)}% of required canonical skills are met across available job drives.</p>
                    <p><strong>Verification:</strong> {selectedStudent.verified ? "Profile officially verified by T&P." : "Profile pending official verification (Caps score impact)."}</p>
                  </div>

                  <div className="flex items-center justify-between p-3.5 bg-slate-50 border border-slate-200 rounded-lg">
                    <div>
                      <div className="text-xs font-semibold uppercase tracking-wider text-slate-500">Official Verification</div>
                      <div className="text-sm text-slate-700 mt-0.5">
                        {selectedStudent.verified ? (
                          <span className="text-emerald-700 font-medium">Verified by T&P administration</span>
                        ) : (
                          <span className="text-amber-700 font-medium">Unverified — Student submitted profile awaiting review</span>
                        )}
                      </div>
                    </div>
                    <Button
                      size="sm"
                      variant={selectedStudent.verified ? "secondary" : "default"}
                      onClick={() => handleToggleVerify(selectedStudent.roll_number, !selectedStudent.verified)}
                      isLoading={verifyingRoll === selectedStudent.roll_number}
                    >
                      {selectedStudent.verified ? "Mark Unverified" : "Verify Student"}
                    </Button>
                  </div>

                  <div className="flex items-center justify-between p-3.5 bg-slate-50 border border-slate-200 rounded-lg">
                    <div>
                      <div className="text-xs font-semibold uppercase tracking-wider text-slate-500">Student Account Linking</div>
                      <div className="text-sm text-slate-700 mt-0.5">
                        {isSelectedStudentLinked ? (
                          <span className="text-emerald-700 font-medium">Account successfully linked to this roll number</span>
                        ) : (
                          <span className="text-slate-600">Associate an official roll number with a registered student account.</span>
                        )}
                      </div>
                    </div>
                    {!isSelectedStudentLinked && (
                      <Button
                        size="sm"
                        variant="secondary"
                        onClick={() => {
                          setLinkModalRoll(selectedStudent.roll_number);
                          setIsLinkModalOpen(true);
                        }}
                      >
                        <UserPlus className="w-3.5 h-3.5 mr-1.5" />
                        Link Account
                      </Button>
                    )}
                  </div>
                </div>
              )}

              {/* Supplemental Details Tabs */}
              {activeTab !== 'Readiness' && (
                <>
                  {detailsLoading && (
                    <div className="flex flex-col items-center justify-center py-12 text-slate-500">
                      <Loader2 className="w-8 h-8 animate-spin mb-4 text-indigo-500" />
                      <p>Loading student details...</p>
                    </div>
                  )}

                  {detailsError && !detailsLoading && (
                    <div className="p-4 bg-rose-50 text-rose-700 rounded-lg text-sm">
                      {detailsError}
                    </div>
                  )}

                  {studentDetails && !detailsLoading && !detailsError && (
                    <>
                      {activeTab === 'Skills' && (
                        <div>
                          {studentDetails.canonical_skills && studentDetails.canonical_skills.length > 0 ? (
                            <div className="flex flex-wrap gap-2">
                              {studentDetails.canonical_skills.map((skill, idx) => (
                                <span key={idx} className="px-3 py-1 bg-indigo-50 text-indigo-700 rounded-md text-sm border border-indigo-100">
                                  {skill}
                                </span>
                              ))}
                            </div>
                          ) : (
                            <div className="text-center py-8 text-slate-500 text-sm">
                              No canonical skills found for this student.
                            </div>
                          )}
                        </div>
                      )}

                      {activeTab === 'Tests' && (
                        <div>
                          {studentDetails.test_history && studentDetails.test_history.length > 0 ? (
                            <table className="min-w-full divide-y divide-slate-200 border border-slate-200 rounded-lg overflow-hidden block sm:table">
                              <thead className="bg-slate-50">
                                <tr>
                                  <th className="px-4 py-3 text-left text-xs font-medium text-slate-500 uppercase">Category</th>
                                  <th className="px-4 py-3 text-left text-xs font-medium text-slate-500 uppercase">Score</th>
                                  <th className="px-4 py-3 text-left text-xs font-medium text-slate-500 uppercase">Date Taken</th>
                                </tr>
                              </thead>
                              <tbody className="bg-white divide-y divide-slate-100">
                                {studentDetails.test_history.map((test, idx) => (
                                  <tr key={idx}>
                                    <td className="px-4 py-3 text-sm font-medium text-slate-900">{test.category}</td>
                                    <td className="px-4 py-3 text-sm text-slate-700">{test.score_percentage.toFixed(1)}%</td>
                                    <td className="px-4 py-3 text-sm text-slate-500">
                                      {new Date(test.taken_at).toLocaleDateString()}
                                    </td>
                                  </tr>
                                ))}
                              </tbody>
                            </table>
                          ) : (
                            <div className="text-center py-8 text-slate-500 text-sm">
                              No assessment history available.
                            </div>
                          )}
                        </div>
                      )}

                      {activeTab === 'Applications' && (
                        <div>
                          {studentDetails.applications && studentDetails.applications.length > 0 ? (
                            <table className="min-w-full divide-y divide-slate-200 border border-slate-200 rounded-lg overflow-hidden block sm:table">
                              <thead className="bg-slate-50">
                                <tr>
                                  <th className="px-4 py-3 text-left text-xs font-medium text-slate-500 uppercase">Company</th>
                                  <th className="px-4 py-3 text-left text-xs font-medium text-slate-500 uppercase">Role</th>
                                  <th className="px-4 py-3 text-left text-xs font-medium text-slate-500 uppercase">Applied On</th>
                                  <th className="px-4 py-3 text-left text-xs font-medium text-slate-500 uppercase">Status</th>
                                </tr>
                              </thead>
                              <tbody className="bg-white divide-y divide-slate-100">
                                {studentDetails.applications.map((app, idx) => (
                                  <tr key={idx}>
                                    <td className="px-4 py-3 text-sm font-medium text-slate-900">{app.company_name}</td>
                                    <td className="px-4 py-3 text-sm text-slate-600">{app.role}</td>
                                    <td className="px-4 py-3 text-sm text-slate-500">
                                      {new Date(app.applied_at).toLocaleDateString()}
                                    </td>
                                    <td className="px-4 py-3 whitespace-nowrap">
                                      {getStatusBadge(app.status)}
                                    </td>
                                  </tr>
                                ))}
                              </tbody>
                            </table>
                          ) : (
                            <div className="text-center py-8 text-slate-500 text-sm">
                              No applications found.
                            </div>
                          )}
                        </div>
                      )}
                    </>
                  )}
                </>
              )}
            </div>
          </div>
        )}
      </Modal>

      <LinkStudentModal
        isOpen={isLinkModalOpen}
        onClose={() => setIsLinkModalOpen(false)}
        initialRollNumber={linkModalRoll}
        onSuccess={async (linkedRoll) => {
          setLinkedRollNumbers(prev => new Set(prev).add(linkedRoll));
          setSelectedStudent(prev => prev && prev.roll_number === linkedRoll ? { ...prev, is_linked: true } : prev);
          await fetchData();
          if (selectedStudent && selectedStudent.roll_number === linkedRoll) {
            await fetchStudentDetails(linkedRoll);
          }
        }}
      />
    </div>
  );
};

export default TnpOverview;
