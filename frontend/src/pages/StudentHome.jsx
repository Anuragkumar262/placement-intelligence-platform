import { Send } from "lucide-react"; // or whichever icon library you use
import React, { useEffect, useState, useContext } from 'react';
import { Link } from 'react-router-dom';
import { AuthContext } from '../context/AuthContext';
import client from '../api/client';
import { PageHeader } from '../components/ui/PageHeader';
import { Card, CardContent, CardHeader, CardTitle } from '../components/ui/Card';
import { Badge } from '../components/ui/Badge';
import { Button } from '../components/ui/Button';
import { StatCard } from '../components/ui/StatCard';
import { LoadingState } from '../components/ui/LoadingState';
import { EmptyState, ErrorState } from '../components/ui/States';
import { Briefcase, FileText, CheckCircle2, UserCircle, ArrowRight, Activity, AlertCircle, Award, FolderGit2 } from 'lucide-react';

const parseResumeDetails = (text) => {
  if (!text) return { projects: [], certifications: [] };
  const lines = text.split('\n').map(l => l.trim());
  const projects = [];
  const certifications = [];
  let currentSection = null;
  let currentProject = null;

  const headerRegex = /^(?:EDUCATION|PROFESSIONAL\s+SUMMARY|TECHNICAL\s+SKILLS|WORK\s+EXPERIENCE|EXPERIENCE)$/i;
  const projHeaderRegex = /^(?:TECHNICAL\s+PROJECTS|PROJECTS|ACADEMIC\s+PROJECTS)$/i;
  const certHeaderRegex = /^(?:CERTIFICATIONS?\s*(?:&|AND)?\s*ACHIEVEMENTS?|CERTIFICATIONS?|ACHIEVEMENTS?|HONORS?\s*&?\s*AWARDS?)$/i;

  for (const line of lines) {
    const cleaned = line.replace(/[\ufffd]/g, '-').replace(/^[\u2022\u2023\u25E6\u2043\u2219•–-]\s*/, '').trim();
    if (!cleaned) continue;

    if (projHeaderRegex.test(cleaned)) {
      currentSection = 'projects';
      continue;
    } else if (certHeaderRegex.test(cleaned)) {
      currentSection = 'certifications';
      if (currentProject) {
        projects.push(currentProject);
        currentProject = null;
      }
      continue;
    } else if (headerRegex.test(cleaned)) {
      if (currentSection === 'projects' && currentProject) {
        projects.push(currentProject);
        currentProject = null;
      }
      currentSection = null;
      continue;
    }

    if (cleaned === '-' || cleaned === '•' || cleaned === '–') continue;

    if (currentSection === 'projects') {
      if (cleaned.includes('|') || (!currentProject && cleaned.length < 80)) {
        if (currentProject) {
          projects.push(currentProject);
        }
        const parts = cleaned.split('|');
        currentProject = {
          title: parts[0].trim(),
          tag: parts.length > 1 ? parts[1].trim() : '',
          desc: []
        };
      } else if (currentProject) {
        currentProject.desc.push(cleaned);
      }
    } else if (currentSection === 'certifications') {
      if (cleaned.length > 3 && !/^[-•–\s]+$/.test(cleaned)) {
        certifications.push(cleaned);
      }
    }
  }

  if (currentProject) {
    projects.push(currentProject);
  }

  return { projects, certifications };
};

const StudentHome = () => {
  const { user } = useContext(AuthContext);
  const [loading, setLoading] = useState(true);
  const [profile, setProfile] = useState(null);
  const [recommendedJobs, setRecommendedJobs] = useState([]);
  const [allJobs, setAllJobs] = useState([]);
  const [applicationsCount, setApplicationsCount] = useState(0);
  const [error, setError] = useState(null);

  const resumeDetails = React.useMemo(() => parseResumeDetails(profile?.resume_text), [profile?.resume_text]);

  useEffect(() => {
    const fetchDashboardData = async () => {
      try {
        setLoading(true);
        setError(null);
        
        // Fetch Profile
        let profileData = null;
        try {
          const profileRes = await client.get('/student/profile');
          profileData = profileRes.data;
          setProfile(profileData);
        } catch (err) {
          if (err.response?.status !== 404) {
            throw err;
          }
          // Profile doesn't exist yet
        }

        const rollNumber = profileData?.roll_number || user?.roll_number;

        if (rollNumber) {
          // Fetch Recommended Jobs
          try {
            const recJobsRes = await client.get(`/student/${rollNumber}/recommended-jobs`);
            setRecommendedJobs(recJobsRes.data.recommendations || []);
          } catch (err) {
            console.error("Failed to fetch recommended jobs", err);
          }

          // Fetch All Active Jobs (for summary counts)
          try {
            const jobsRes = await client.get(`/jobs/list/${rollNumber}`);
            setAllJobs(jobsRes.data.available_drives || jobsRes.data.jobs || []);
          } catch (err) {
            console.error("Failed to fetch jobs list", err);
          }

          // Fetch Applications Count
          try {
            const appsRes = await client.get('/student/applications');
            setApplicationsCount(Array.isArray(appsRes.data) ? appsRes.data.length : 0);
          } catch (err) {
            console.error("Failed to fetch applications", err);
          }
        }
      } catch (err) {
        setError(err.response?.data?.detail || "Failed to load dashboard data. Please try again.");
      } finally {
        setLoading(false);
      }
    };

    fetchDashboardData();
  }, [user]);

  if (loading) return <LoadingState message="Loading your dashboard..." />;
  if (error) return <ErrorState message={error} onRetry={() => window.location.reload()} />;

  const eligibleJobsCount = allJobs.filter(j => j.is_eligible).length;
  const activeJobsCount = allJobs.length;

  return (
    <div className="space-y-8 pb-8">
      {/* 1. Header Section */}
      <PageHeader 
        title={`Welcome, ${profile?.official_name || user?.email.split('@')[0]}`} 
        description={profile?.roll_number ? `Roll No: ${profile.roll_number} | Track your placement readiness and opportunities.` : "Track your placement readiness and opportunities."}
      />

      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        {/* 2. Profile Status */}
        <Card className="md:col-span-1">
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <UserCircle className="w-5 h-5 text-indigo-600" />
              Profile Status
            </CardTitle>
          </CardHeader>
          <CardContent>
            {profile ? (
              <div className="space-y-4">
                <div className="flex justify-between items-center pb-3 border-b border-slate-100">
                  <span className="text-sm text-slate-500">Status</span>
                  <Badge variant="success">Available</Badge>
                </div>
                <div className="flex justify-between items-center pb-3 border-b border-slate-100">
                  <span className="text-sm text-slate-500">Verified</span>
                  <Badge variant={profile.is_verified ? "success" : "warning"}>
                    {profile.is_verified ? "Yes" : "Pending"}
                  </Badge>
                </div>
                <div className="flex justify-between items-center">
                  <span className="text-sm text-slate-500">CGPA</span>
                  <span className="text-sm font-medium text-slate-900">{profile.official_cgpa}</span>
                </div>
                <div className="pt-2">
                  <Link to="/student/profile">
                    <Button variant="outline" className="w-full text-xs" size="sm">View Full Profile</Button>
                  </Link>
                </div>
              </div>
            ) : (
              <EmptyState 
                icon={UserCircle} 
                title={user?.roll_number ? "Profile Not Found" : "Account Awaiting T&P Link"}
                description={user?.roll_number
                  ? "Your profile is not yet available. Please upload your resume to get started."
                  : "Your registered account is pending official linking by the T&P team. Check status or contact placement administration."}
                action={<Link to="/student/profile"><Button size="sm">{user?.roll_number ? "Setup Profile" : "View Link Status"}</Button></Link>}
              />
            )}
          </CardContent>
        </Card>

        {/* 3. Skills Section */}
        <Card className="md:col-span-2">
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <CheckCircle2 className="w-5 h-5 text-indigo-600" />
              Your Verified Skills
            </CardTitle>
          </CardHeader>
          <CardContent>
            {profile?.skills && profile.skills.length > 0 ? (
              <div className="flex flex-wrap gap-2">
                {profile.skills.map((skill, index) => (
                  <Badge key={index} variant="primary" className="px-3 py-1">
                    {skill}
                  </Badge>
                ))}
              </div>
            ) : (
              <div className="flex flex-col items-center justify-center p-6 text-center bg-slate-50 rounded-md border border-dashed border-slate-200">
                <p className="text-sm text-slate-500 mb-4">No skills mapped yet. Make sure your resume is parsed.</p>
                <Link to="/student/profile">
                  <Button variant="outline" size="sm">Update Skills</Button>
                </Link>
              </div>
            )}
          </CardContent>
        </Card>
      </div>

      {/* 4. Projects & Certifications from Resume */}
      {(resumeDetails.projects.length > 0 || resumeDetails.certifications.length > 0) && (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          {/* Projects Card */}
          <Card className="flex flex-col shadow-sm border border-slate-200">
            <CardHeader className="pb-3 border-b border-slate-100 bg-slate-50/50">
              <div className="flex items-center justify-between">
                <CardTitle className="flex items-center gap-2 text-base font-bold text-slate-900">
                  <FolderGit2 className="w-5 h-5 text-indigo-600" />
                  Projects (from Resume)
                </CardTitle>
                <Badge variant="secondary">{resumeDetails.projects.length} Projects</Badge>
              </div>
            </CardHeader>
            <CardContent className="pt-4 flex-1 space-y-4">
              {resumeDetails.projects.length > 0 ? (
                resumeDetails.projects.map((proj, idx) => (
                  <div key={idx} className="p-4 bg-slate-50/80 rounded-lg border border-slate-200/80 hover:border-indigo-200 transition-colors">
                    <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-1 mb-2">
                      <h4 className="font-bold text-slate-900 text-sm">{proj.title}</h4>
                      {proj.tag && (
                        <span className="text-xs font-medium px-2 py-0.5 rounded bg-indigo-50 text-indigo-700 border border-indigo-100">
                          {proj.tag}
                        </span>
                      )}
                    </div>
                    {proj.desc && proj.desc.length > 0 && (
                      <ul className="space-y-1.5 mt-2 text-xs text-slate-600 list-disc list-inside leading-relaxed">
                        {proj.desc.map((pt, pIdx) => (
                          <li key={pIdx}>
                            {pt}
                          </li>
                        ))}
                      </ul>
                    )}
                  </div>
                ))
              ) : (
                <p className="text-sm text-slate-500 italic">No projects detected in uploaded resume.</p>
              )}
            </CardContent>
          </Card>

          {/* Certifications & Achievements Card */}
          <Card className="flex flex-col shadow-sm border border-slate-200">
            <CardHeader className="pb-3 border-b border-slate-100 bg-slate-50/50">
              <div className="flex items-center justify-between">
                <CardTitle className="flex items-center gap-2 text-base font-bold text-slate-900">
                  <Award className="w-5 h-5 text-amber-600" />
                  Certifications & Achievements
                </CardTitle>
                <Badge variant="secondary">{resumeDetails.certifications.length} Credentials</Badge>
              </div>
            </CardHeader>
            <CardContent className="pt-4 flex-1">
              {resumeDetails.certifications.length > 0 ? (
                <div className="space-y-2.5">
                  {resumeDetails.certifications.map((cert, idx) => (
                    <div key={idx} className="flex items-start gap-2.5 p-3 rounded-lg bg-amber-50/40 border border-amber-200/60 text-xs text-slate-800">
                      <Award className="w-4 h-4 text-amber-600 shrink-0 mt-0.5" />
                      <span className="font-medium leading-snug">{cert}</span>
                    </div>
                  ))}
                </div>
              ) : (
                <p className="text-sm text-slate-500 italic">No certifications or achievements detected in uploaded resume.</p>
              )}
            </CardContent>
          </Card>
        </div>
      )}

      {/* 5. Placement Opportunities Summary */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <StatCard 
          title="Active Drives" 
          value={activeJobsCount.toString()} 
          icon={Briefcase} 
        />
        <StatCard 
          title="Eligible Drives" 
          value={eligibleJobsCount.toString()} 
          icon={CheckCircle2} 
        />
        <StatCard 
          title="Recommended" 
          value={recommendedJobs.length.toString()} 
          icon={Activity} 
        />
        <StatCard 
          title="Applications" 
          value={applicationsCount.toString()} 
          icon={FileText} 
        />
      </div>

      {/* 4. Recommended Jobs */}
      <div>
        <div className="flex items-center justify-between mb-4">
          <h2 className="text-lg font-bold text-slate-900">Recommended Jobs</h2>
          <Link to="/student/jobs" className="text-sm font-medium text-indigo-600 hover:text-indigo-700 flex items-center">
            View All <ArrowRight className="w-4 h-4 ml-1" />
          </Link>
        </div>
        
        {recommendedJobs.length > 0 ? (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            {recommendedJobs.map((rec, index) => {
              const role = rec.role || rec.job?.role || 'Opportunity';
              const company = rec.company || rec.company_name || rec.job?.company_name || 'Hiring Partner';
              const cgpaCutoff = rec.cgpa_cutoff ?? rec.job?.cgpa_cutoff ?? 0;
              const matchScore = rec.match_percentage ?? rec.match_score ?? 0;

              return (
                <Card key={index} className="flex flex-col h-full hover:border-indigo-200 transition-colors">
                  <CardContent className="p-5 flex-1">
                    <div className="flex justify-between items-start mb-3">
                      <div>
                        <h3 className="font-semibold text-slate-900 truncate" title={role}>
                          {role}
                        </h3>
                        <p className="text-sm text-slate-500">{company}</p>
                      </div>
                      <Badge variant="success">{matchScore}% Match</Badge>
                    </div>
                    <div className="flex items-center gap-4 text-xs text-slate-500 mt-4">
                      <span className="flex items-center gap-1">
                        <Briefcase className="w-3.5 h-3.5" />
                        Active
                      </span>
                      <span className="flex items-center gap-1">
                        <AlertCircle className="w-3.5 h-3.5" />
                        CGPA: {cgpaCutoff}+
                      </span>
                    </div>
                  </CardContent>
                  <div className="p-4 border-t border-slate-100 bg-slate-50">
                    <Link to={`/student/jobs`} className="w-full block">
                      <Button variant="ghost" className="w-full text-indigo-600 hover:text-indigo-700 bg-white border border-slate-200">
                        View Details
                      </Button>
                    </Link>
                  </div>
                </Card>
              );
            })}
          </div>
        ) : (
          <Card>
            <CardContent className="p-0">
              <EmptyState 
                icon={Briefcase} 
                title="No Recommendations Yet" 
                description="We couldn't find any job recommendations based on your current profile." 
              />
            </CardContent>
          </Card>
        )}
      </div>

      {/* 6. Quick Actions */}
      <div>
        <h2 className="text-lg font-bold text-slate-900 mb-4">Quick Actions</h2>
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
          <Link to="/student/profile" className="flex items-center gap-3 p-4 bg-white border border-slate-200 rounded-lg shadow-sm hover:border-indigo-300 hover:shadow transition-all group">
            <div className="p-2 bg-indigo-50 text-indigo-600 rounded-md group-hover:bg-indigo-600 group-hover:text-white transition-colors">
              <UserCircle className="w-5 h-5" />
            </div>
            <span className="font-medium text-slate-800">View Profile</span>
          </Link>
          <Link to="/student/jobs" className="flex items-center gap-3 p-4 bg-white border border-slate-200 rounded-lg shadow-sm hover:border-indigo-300 hover:shadow transition-all group">
            <div className="p-2 bg-indigo-50 text-indigo-600 rounded-md group-hover:bg-indigo-600 group-hover:text-white transition-colors">
              <Briefcase className="w-5 h-5" />
            </div>
            <span className="font-medium text-slate-800">Explore Jobs</span>
          </Link>
          <Link to="/student/tests" className="flex items-center gap-3 p-4 bg-white border border-slate-200 rounded-lg shadow-sm hover:border-indigo-300 hover:shadow transition-all group">
            <div className="p-2 bg-indigo-50 text-indigo-600 rounded-md group-hover:bg-indigo-600 group-hover:text-white transition-colors">
              <FileText className="w-5 h-5" />
            </div>
            <span className="font-medium text-slate-800">Take Mock Test</span>
          </Link>
          <Link to="/student/applications" className="flex items-center gap-3 p-4 bg-white border border-slate-200 rounded-lg shadow-sm hover:border-indigo-300 hover:shadow transition-all group">
            <div className="p-2 bg-indigo-50 text-indigo-600 rounded-md group-hover:bg-indigo-600 group-hover:text-white transition-colors">
              <Send className="w-5 h-5" />
            </div>
            <span className="font-medium text-slate-800">My Applications</span>
          </Link>
        </div>
      </div>
    </div>
  );
};

export default StudentHome;
