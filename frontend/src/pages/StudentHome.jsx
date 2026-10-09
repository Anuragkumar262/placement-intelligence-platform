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
import { Briefcase, FileText, CheckCircle2, UserCircle, ArrowRight, Activity, AlertCircle } from 'lucide-react';

const StudentHome = () => {
  const { user } = useContext(AuthContext);
  const [loading, setLoading] = useState(true);
  const [profile, setProfile] = useState(null);
  const [recommendedJobs, setRecommendedJobs] = useState([]);
  const [allJobs, setAllJobs] = useState([]);
  const [error, setError] = useState(null);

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
            setAllJobs(jobsRes.data.jobs || []);
          } catch (err) {
            console.error("Failed to fetch jobs list", err);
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
          value="--" // No endpoint exists for applications yet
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
            {recommendedJobs.map((rec, index) => (
              <Card key={index} className="flex flex-col h-full hover:border-indigo-200 transition-colors">
                <CardContent className="p-5 flex-1">
                  <div className="flex justify-between items-start mb-3">
                    <div>
                      <h3 className="font-semibold text-slate-900 truncate" title={rec.job.role}>
                        {rec.job.role}
                      </h3>
                      <p className="text-sm text-slate-500">{rec.job.company_name}</p>
                    </div>
                    {rec.match_score !== undefined && (
                      <Badge variant="success">{rec.match_score}% Match</Badge>
                    )}
                  </div>
                  <div className="flex items-center gap-4 text-xs text-slate-500 mt-4">
                    <span className="flex items-center gap-1">
                      <Briefcase className="w-3.5 h-3.5" />
                      Active
                    </span>
                    <span className="flex items-center gap-1">
                      <AlertCircle className="w-3.5 h-3.5" />
                      CGPA: {rec.job.cgpa_cutoff}+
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
            ))}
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
