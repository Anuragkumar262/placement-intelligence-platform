import React, { useEffect, useState, useContext } from 'react';
import { AuthContext } from '../context/AuthContext';
import client from '../api/client';
import { PageHeader } from '../components/ui/PageHeader';
import { Card, CardContent, CardHeader, CardTitle, CardFooter } from '../components/ui/Card';
import { Badge } from '../components/ui/Badge';
import { Button } from '../components/ui/Button';
import { LoadingState } from '../components/ui/LoadingState';
import { EmptyState, ErrorState } from '../components/ui/States';
import { Modal } from '../components/ui/Modal';
import { Alert } from '../components/ui/Alert';
import { Input } from '../components/ui/Input';
import { Briefcase, Building2, GraduationCap, CheckCircle2, AlertCircle, Info, BrainCircuit, ExternalLink, Calendar, Search, Plus } from 'lucide-react';

const StudentJobs = () => {
  const { user } = useContext(AuthContext);
  
  // Data States
  const [recommendedJobs, setRecommendedJobs] = useState([]);
  const [allJobs, setAllJobs] = useState([]);
  
  // Loading & Error States
  const [loadingRecs, setLoadingRecs] = useState(true);
  const [errorRecs, setErrorRecs] = useState(null);
  
  const [loadingAll, setLoadingAll] = useState(true);
  const [errorAll, setErrorAll] = useState(null);
  
  // Search state
  const [searchQuery, setSearchQuery] = useState("");

  // Job Detail Modal State
  const [selectedJobId, setSelectedJobId] = useState(null);
  const [selectedEligibility, setSelectedEligibility] = useState(null);
  const [isDetailModalOpen, setIsDetailModalOpen] = useState(false);
  const [jobDetail, setJobDetail] = useState(null);
  const [loadingDetail, setLoadingDetail] = useState(false);
  const [errorDetail, setErrorDetail] = useState(null);

  // Career View State
  const [careerView, setCareerView] = useState(null);
  const [loadingCareerView, setLoadingCareerView] = useState(false);
  const [errorCareerView, setErrorCareerView] = useState(null);
  const [addingSkillName, setAddingSkillName] = useState(null);
  const [completedSteps, setCompletedSteps] = useState(() => {
    try {
      const saved = localStorage.getItem('pip_learning_progress');
      return saved ? JSON.parse(saved) : {};
    } catch {
      return {};
    }
  });

  const toggleStep = (stepText) => {
    setCompletedSteps(prev => {
      const updated = { ...prev, [stepText]: !prev[stepText] };
      try {
        localStorage.setItem('pip_learning_progress', JSON.stringify(updated));
      } catch (e) {}
      return updated;
    });
  };

  // Application State
  const [isApplyModalOpen, setIsApplyModalOpen] = useState(false);
  const [applying, setApplying] = useState(false);
  const [applyError, setApplyError] = useState(null);
  const [applySuccess, setApplySuccess] = useState(null);

  const fetchRecommendations = async () => {
    if (!user?.roll_number) {
      setLoadingRecs(false);
      return;
    }
    try {
      setLoadingRecs(true);
      setErrorRecs(null);
      const res = await client.get(`/student/${user.roll_number}/recommended-jobs`);
      setRecommendedJobs(res.data.recommendations || []);
    } catch (err) {
      setErrorRecs(err.response?.data?.detail || "Failed to load recommendations.");
    } finally {
      setLoadingRecs(false);
    }
  };

  const fetchAllJobs = async () => {
    if (!user?.roll_number) {
      setLoadingAll(false);
      return;
    }
    try {
      setLoadingAll(true);
      setErrorAll(null);
      const res = await client.get(`/jobs/list/${user.roll_number}`);
      setAllJobs(res.data.available_drives || []);
    } catch (err) {
      setErrorAll(err.response?.data?.detail || "Failed to load job list.");
    } finally {
      setLoadingAll(false);
    }
  };

  useEffect(() => {
    fetchRecommendations();
    fetchAllJobs();
  }, [user]);

  const handleViewJob = async (jobId, eligibilityInfo) => {
    setSelectedJobId(jobId);
    setSelectedEligibility(eligibilityInfo);
    setIsDetailModalOpen(true);
    setJobDetail(null);
    setCareerView(null);
    setApplyError(null);
    setApplySuccess(null);
    
    try {
      setLoadingDetail(true);
      setErrorDetail(null);
      const res = await client.get(`/jobs/${jobId}`);
      setJobDetail(res.data);
    } catch (err) {
      setErrorDetail(err.response?.data?.detail || "Failed to load job details.");
    } finally {
      setLoadingDetail(false);
    }
  };

  const handleViewCareerFit = async () => {
    if (!selectedJobId || !user?.roll_number) return;
    try {
      setLoadingCareerView(true);
      setErrorCareerView(null);
      const res = await client.get(`/student/${user.roll_number}/jobs/${selectedJobId}/career-view`);
      setCareerView(res.data.career_view);
    } catch (err) {
      setErrorCareerView(err.response?.data?.detail || "Failed to load career view.");
    } finally {
      setLoadingCareerView(false);
    }
  };

  const handleAddSkillFromCareerFit = async (skillName) => {
    try {
      setAddingSkillName(skillName);
      await client.post('/student/skills', { skill: skillName });
      await handleViewCareerFit();
      fetchRecommendations();
    } catch (err) {
      alert(err.response?.data?.detail || "Failed to add skill.");
    } finally {
      setAddingSkillName(null);
    }
  };

  const handleApplyClick = () => {
    setIsApplyModalOpen(true);
  };

  const executeApply = async () => {
    if (!selectedJobId) return;
    try {
      setApplying(true);
      setApplyError(null);
      const res = await client.post('/jobs/apply', { job_id: selectedJobId });
      setApplySuccess(res.data.message);
      setIsApplyModalOpen(false);
      // Refresh the job list to reflect application status
      fetchAllJobs();
      // Update selected eligibility locally so the modal reflects the new state immediately
      setSelectedEligibility(prev => ({
        ...prev,
        is_eligible: false,
        eligibility_message: "Already applied. Current status: SUBMITTED" // Generic fallback until refresh completes
      }));
    } catch (err) {
      setApplyError(err.response?.data?.detail || "Failed to apply.");
      setIsApplyModalOpen(false);
    } finally {
      setApplying(false);
    }
  };

  const filteredJobs = allJobs.filter(job => 
    job.company_name.toLowerCase().includes(searchQuery.toLowerCase()) ||
    job.role.toLowerCase().includes(searchQuery.toLowerCase())
  );

  return (
    <div className="space-y-8 pb-8">
      <PageHeader 
        title="Job Opportunities" 
        description="Explore active placement drives, view your eligibility, and track skill matches." 
      />

      {/* Recommended Jobs Section */}
      <div>
        <h2 className="text-xl font-bold text-slate-900 mb-4 flex items-center gap-2">
          <BrainCircuit className="w-5 h-5 text-indigo-600" />
          AI Recommended Drives
        </h2>
        
        {loadingRecs ? (
          <Card><CardContent><LoadingState message="Finding your best matches..." /></CardContent></Card>
        ) : errorRecs ? (
          <Card><CardContent><ErrorState message={errorRecs} onRetry={fetchRecommendations} /></CardContent></Card>
        ) : recommendedJobs.length > 0 ? (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            {recommendedJobs.map((rec) => (
              <Card key={`rec-${rec.job_id}`} className="flex flex-col h-full hover:border-indigo-200 transition-colors">
                <CardHeader className="pb-3 border-b border-slate-100">
                  <div className="flex justify-between items-start">
                    <div className="min-w-0 pr-2">
                      <CardTitle className="truncate" title={rec.role}>{rec.role}</CardTitle>
                      <p className="text-sm text-slate-500 font-medium truncate" title={rec.company}>{rec.company}</p>
                    </div>
                    <Badge variant="success" className="whitespace-nowrap shrink-0">{rec.match_percentage}% Match</Badge>
                  </div>
                </CardHeader>
                <CardContent className="pt-4 flex-1 space-y-4">
                  <div className="flex items-center gap-2 text-sm text-slate-600">
                    <GraduationCap className="w-4 h-4 text-slate-400" />
                    <span>Min CGPA: <span className="font-medium text-slate-900">{rec.cgpa_cutoff}</span></span>
                  </div>
                  
                  {rec.matched_skills && rec.matched_skills.length > 0 && (
                    <div>
                      <p className="text-xs font-semibold text-slate-500 mb-2 uppercase tracking-wider">Matched Skills</p>
                      <div className="flex flex-wrap gap-1.5">
                        {rec.matched_skills.slice(0, 4).map((s, i) => (
                          <Badge key={i} variant="primary" className="text-[10px] px-1.5 py-0">{s}</Badge>
                        ))}
                        {rec.matched_skills.length > 4 && (
                          <span className="text-xs text-slate-500 font-medium">+{rec.matched_skills.length - 4}</span>
                        )}
                      </div>
                    </div>
                  )}
                  {rec.missing_skills && rec.missing_skills.length > 0 && (
                    <div>
                      <p className="text-xs font-semibold text-slate-500 mb-2 uppercase tracking-wider">Missing Skills</p>
                      <div className="flex flex-wrap gap-1.5">
                        {rec.missing_skills.slice(0, 3).map((s, i) => (
                          <Badge key={i} variant="outline" className="text-[10px] px-1.5 py-0 text-slate-500">{s}</Badge>
                        ))}
                        {rec.missing_skills.length > 3 && (
                          <span className="text-xs text-slate-500 font-medium">+{rec.missing_skills.length - 3}</span>
                        )}
                      </div>
                    </div>
                  )}
                </CardContent>
                <CardFooter className="bg-slate-50 py-3">
                  <Button 
                    variant="ghost" 
                    className="w-full text-indigo-600 border border-slate-200 bg-white hover:bg-slate-50"
                    onClick={() => {
                      // We need the eligibility info from allJobs if possible
                      const allJobMatch = allJobs.find(j => j.job_id === rec.job_id);
                      handleViewJob(rec.job_id, allJobMatch || { is_eligible: true, eligibility_message: "Eligible" });
                    }}
                  >
                    View Opportunity
                  </Button>
                </CardFooter>
              </Card>
            ))}
          </div>
        ) : (
          <Card>
            <CardContent className="p-0">
              <EmptyState 
                icon={BrainCircuit} 
                title="No Recommendations" 
                description="Upload or update your resume profile to get AI-powered job recommendations." 
              />
            </CardContent>
          </Card>
        )}
      </div>

      {/* All Available Drives Section */}
      <div>
        <div className="flex flex-col sm:flex-row sm:items-center justify-between mb-4 gap-4">
          <h2 className="text-xl font-bold text-slate-900 flex items-center gap-2">
            <Briefcase className="w-5 h-5 text-indigo-600" />
            All Active Drives
          </h2>
          <div className="relative w-full sm:w-72">
            <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-slate-400" />
            <Input 
              placeholder="Search roles or companies..." 
              className="pl-9"
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
            />
          </div>
        </div>

        {loadingAll ? (
          <Card><CardContent><LoadingState message="Loading placement drives..." /></CardContent></Card>
        ) : errorAll ? (
          <Card><CardContent><ErrorState message={errorAll} onRetry={fetchAllJobs} /></CardContent></Card>
        ) : filteredJobs.length > 0 ? (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            {filteredJobs.map((job) => {
              const recMatch = recommendedJobs.find(r => r.job_id === job.job_id);
              const matchPct = recMatch ? recMatch.match_percentage : (job.match_percentage ?? 0);

              return (
              <Card key={`all-${job.job_id}`} className="flex flex-col h-full hover:border-indigo-200 transition-colors">
                <CardHeader className="pb-3 border-b border-slate-100">
                  <div className="flex justify-between items-start">
                    <div className="min-w-0 pr-2">
                      <CardTitle className="truncate text-lg" title={job.role}>{job.role}</CardTitle>
                      <p className="text-sm text-slate-500 font-medium truncate flex items-center gap-1 mt-1" title={job.company_name}>
                        <Building2 className="w-4 h-4" /> {job.company_name}
                      </p>
                    </div>
                    {matchPct !== null && (
                      <Badge 
                        variant={matchPct >= 60 ? "success" : matchPct > 0 ? "warning" : "outline"} 
                        className="whitespace-nowrap shrink-0"
                      >
                        {matchPct}% Match
                      </Badge>
                    )}
                  </div>
                </CardHeader>
                <CardContent className="pt-4 flex-1 space-y-4">
                  <div className="flex items-center gap-2 text-sm text-slate-600">
                    <GraduationCap className="w-4 h-4 text-slate-400" />
                    <span>Cutoff: <span className="font-medium text-slate-900">{job.cgpa_cutoff}</span></span>
                  </div>
                  
                  <div className="pt-2">
                    {job.is_eligible ? (
                      <div className="flex items-start gap-2 text-sm text-emerald-700 bg-emerald-50 p-2 rounded-md border border-emerald-100">
                        <CheckCircle2 className="w-4 h-4 mt-0.5 shrink-0" />
                        <span>{job.eligibility_message}</span>
                      </div>
                    ) : (
                      <div className="flex items-start gap-2 text-sm text-amber-700 bg-amber-50 p-2 rounded-md border border-amber-100">
                        <AlertCircle className="w-4 h-4 mt-0.5 shrink-0" />
                        <span>{job.eligibility_message}</span>
                      </div>
                    )}
                  </div>
                </CardContent>
                <CardFooter className="bg-slate-50 py-3 gap-3">
                  <Button 
                    className="w-full"
                    onClick={() => handleViewJob(job.job_id, job)}
                  >
                    View Details
                  </Button>
                </CardFooter>
              </Card>
              );
            })}
          </div>
        ) : (
          <Card>
            <CardContent className="p-0">
              <EmptyState 
                icon={Briefcase} 
                title={searchQuery ? "No matching drives" : "No active drives"} 
                description={searchQuery ? "Try adjusting your search terms." : "There are currently no active placement drives."} 
              />
            </CardContent>
          </Card>
        )}
      </div>

      {/* Job Detail Modal */}
      <Modal
        isOpen={isDetailModalOpen}
        onClose={() => setIsDetailModalOpen(false)}
        title="Opportunity Details"
        className="max-w-2xl w-full"
      >
        {loadingDetail ? (
          <LoadingState message="Loading job details..." />
        ) : errorDetail ? (
          <ErrorState message={errorDetail} />
        ) : jobDetail ? (
          <div className="space-y-6">
            {/* Header info */}
            <div>
              <h2 className="text-2xl font-bold text-slate-900">{jobDetail.role}</h2>
              <div className="flex flex-wrap items-center gap-x-4 gap-y-2 mt-2 text-slate-600 text-sm">
                <span className="flex items-center gap-1 font-medium"><Building2 className="w-4 h-4" /> {jobDetail.company_name}</span>
                <span className="flex items-center gap-1"><GraduationCap className="w-4 h-4" /> CGPA Cutoff: {jobDetail.cgpa_cutoff}</span>
                <span className="flex items-center gap-1"><Calendar className="w-4 h-4" /> Posted: {new Date(jobDetail.created_at).toLocaleDateString()}</span>
              </div>
            </div>

            {/* Application alerts */}
            {applySuccess && <Alert variant="success">{applySuccess}</Alert>}
            {applyError && <Alert variant="error">{applyError}</Alert>}

            {selectedEligibility && !selectedEligibility.is_eligible && (
              <Alert variant="warning" className="bg-amber-50 text-amber-800 border-amber-200">
                <div className="flex gap-2">
                  <AlertCircle className="w-5 h-5 shrink-0" />
                  <span>{selectedEligibility.eligibility_message}</span>
                </div>
              </Alert>
            )}

            {/* Description */}
            <div>
              <h3 className="font-semibold text-slate-900 mb-2">Job Description</h3>
              <div className="bg-slate-50 p-4 rounded-md border border-slate-200 text-sm text-slate-700 whitespace-pre-wrap">
                {jobDetail.jd_text}
              </div>
            </div>

            {/* Career View Section */}
            <div>
              {!careerView && !loadingCareerView && (
                <Button variant="secondary" onClick={handleViewCareerFit} className="w-full flex items-center gap-2">
                  <BrainCircuit className="w-4 h-4" /> View AI Career Fit Analysis
                </Button>
              )}
              
              {loadingCareerView && (
                <div className="p-6 border border-slate-200 rounded-lg bg-indigo-50/50 flex flex-col items-center">
                  <LoadingState message="Analyzing your skill gap and generating recommendations..." />
                </div>
              )}

              {errorCareerView && (
                <Alert variant="error">{errorCareerView}</Alert>
              )}

              {careerView && (
                <div className="border border-indigo-100 rounded-lg overflow-hidden">
                  <div className="bg-indigo-50 p-4 border-b border-indigo-100 flex justify-between items-center">
                    <h3 className="font-bold text-indigo-900 flex items-center gap-2">
                      <BrainCircuit className="w-5 h-5" /> AI Career Fit
                    </h3>
                    <Badge variant="primary" className="text-sm px-2.5 py-1">{careerView.match_percentage}% Skill Match</Badge>
                  </div>
                  
                  <div className="p-4 space-y-4 bg-white">
                    {/* Compatibility Progress Bar */}
                    <div className="space-y-1.5 p-3 rounded-lg bg-slate-50 border border-slate-100">
                      <div className="flex justify-between text-xs font-semibold text-slate-700">
                        <span>Placement Compatibility & Skill Coverage</span>
                        <span>{careerView.match_percentage}%</span>
                      </div>
                      <div className="w-full bg-slate-200 rounded-full h-2 overflow-hidden">
                        <div
                          className={`h-2 rounded-full transition-all duration-500 ${
                            careerView.match_percentage >= 70 ? 'bg-emerald-500' :
                            careerView.match_percentage >= 40 ? 'bg-indigo-500' : 'bg-amber-500'
                          }`}
                          style={{ width: `${careerView.match_percentage}%` }}
                        />
                      </div>
                    </div>

                    <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                      <div>
                        <p className="text-xs font-bold text-slate-500 uppercase tracking-wider mb-2">Matched Skills</p>
                        {careerView.matched_skills?.length > 0 ? (
                          <div className="flex flex-wrap gap-1.5">
                            {careerView.matched_skills.map((s, i) => (
                              <Badge key={i} variant="primary" className="bg-indigo-50 text-indigo-700 border-indigo-200">
                                ✓ {s}
                              </Badge>
                            ))}
                          </div>
                        ) : (
                          <span className="text-xs text-slate-500 italic">None matched yet</span>
                        )}
                      </div>
                      <div>
                        <p className="text-xs font-bold text-slate-500 uppercase tracking-wider mb-2">Missing Skills</p>
                        {careerView.missing_skills?.length > 0 ? (
                          <div className="flex flex-wrap gap-1.5">
                            {careerView.missing_skills.map((s, i) => (
                              <span
                                key={i}
                                className="inline-flex items-center gap-1 px-2 py-0.5 rounded bg-slate-50 text-slate-700 text-xs border border-slate-200"
                              >
                                <span>{s}</span>
                                <button
                                  type="button"
                                  onClick={() => handleAddSkillFromCareerFit(s)}
                                  disabled={addingSkillName === s}
                                  className="text-indigo-600 hover:text-indigo-800 font-semibold text-[11px] hover:underline"
                                  title={`I know ${s} - Add to my skills`}
                                >
                                  {addingSkillName === s ? "..." : "+ Add"}
                                </button>
                              </span>
                            ))}
                          </div>
                        ) : (
                          <span className="text-xs text-emerald-600 font-medium">All required skills matched!</span>
                        )}
                      </div>
                    </div>

                    {careerView.learning_path && careerView.learning_path.length > 0 && (
                      <div className="pt-2">
                        <div className="flex items-center justify-between mb-2">
                          <p className="text-xs font-bold text-slate-500 uppercase tracking-wider">
                            Interactive Learning Roadmap & Career Guidance
                          </p>
                          <span className="text-xs text-indigo-600 font-medium">
                            {careerView.learning_path.filter(s => completedSteps[s]).length} of {careerView.learning_path.length} completed
                          </span>
                        </div>
                        <div className="space-y-2">
                          {careerView.learning_path.map((step, idx) => {
                            const isDone = !!completedSteps[step];
                            return (
                              <div
                                key={idx}
                                className={`flex items-start gap-2.5 p-3 rounded-lg border transition-colors ${
                                  isDone ? 'bg-emerald-50/70 border-emerald-200' : 'bg-slate-50 border-slate-200'
                                }`}
                              >
                                <button
                                  type="button"
                                  onClick={() => toggleStep(step)}
                                  className="mt-0.5 shrink-0 focus:outline-none"
                                  title={isDone ? "Mark as in-progress" : "Mark as completed"}
                                >
                                  {isDone ? (
                                    <CheckCircle2 className="w-4 h-4 text-emerald-600" />
                                  ) : (
                                    <div className="w-4 h-4 rounded-full border-2 border-slate-300 hover:border-indigo-500 flex items-center justify-center text-[9px] font-bold text-slate-500">
                                      {idx + 1}
                                    </div>
                                  )}
                                </button>
                                <span className={`text-sm ${isDone ? 'line-through text-slate-500' : 'text-slate-800'}`}>
                                  {step}
                                </span>
                              </div>
                            );
                          })}
                        </div>
                      </div>
                    )}

                    {careerView.resume_tailoring_tip && (
                      <div className="pt-2">
                        <p className="text-xs font-bold text-slate-500 uppercase tracking-wider mb-2">Resume Tip</p>
                        <div className="text-sm text-slate-700 bg-indigo-50/50 p-3 rounded border border-indigo-100 italic">
                          "{careerView.resume_tailoring_tip}"
                        </div>
                      </div>
                    )}
                  </div>
                </div>
              )}
            </div>

            {/* Modal Actions */}
            <div className="pt-4 border-t border-slate-100 flex justify-end gap-3 sticky bottom-0 bg-white">
              <Button variant="ghost" onClick={() => setIsDetailModalOpen(false)}>Close</Button>
              {selectedEligibility?.is_eligible && (
                <Button onClick={handleApplyClick} className="flex items-center gap-2">
                  <ExternalLink className="w-4 h-4" /> Apply Now
                </Button>
              )}
            </div>
          </div>
        ) : null}
      </Modal>

      {/* Confirmation Modal for Apply */}
      <Modal
        isOpen={isApplyModalOpen}
        onClose={() => setIsApplyModalOpen(false)}
        title="Confirm Application"
      >
        <div className="space-y-4">
          <p className="text-sm text-slate-600">
            Are you sure you want to apply for the <strong>{jobDetail?.role}</strong> position at <strong>{jobDetail?.company_name}</strong>?
          </p>
          <div className="flex justify-end gap-3 pt-4 border-t border-slate-100">
            <Button variant="secondary" onClick={() => setIsApplyModalOpen(false)} disabled={applying}>
              Cancel
            </Button>
            <Button onClick={executeApply} isLoading={applying} disabled={applying}>
              Submit Application
            </Button>
          </div>
        </div>
      </Modal>

    </div>
  );
};

export default StudentJobs;
