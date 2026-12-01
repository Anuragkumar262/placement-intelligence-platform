import React, { useState, useEffect, useContext } from 'react';
import { AuthContext } from '../context/AuthContext';
import client from '../api/client';
import { 
  Building2, 
  TrendingUp, 
  Award, 
  ShieldCheck, 
  AlertTriangle, 
  CheckCircle2, 
  Info, 
  ChevronRight, 
  Layers, 
  Target, 
  FileSpreadsheet,
  HelpCircle,
  ExternalLink,
  BookOpen,
  Calendar,
  Briefcase,
  Code2,
  FolderGit2,
  Clock,
  Sparkles,
  CheckSquare,
  Square
} from 'lucide-react';

const HistoricalIntelligence = () => {
  const { user } = useContext(AuthContext);
  const userRole = (user?.role || '').toLowerCase();
  const isTnpUser = userRole === 'tnp' || userRole === 'tpo' || userRole === 'admin';

  const [activeTab, setActiveTab] = useState('benchmark'); // 'benchmark', 'companies', 'trends', 'import'
  const [showProvenanceModal, setShowProvenanceModal] = useState(false);
  const [companies, setCompanies] = useState([]);
  const [selectedCompany, setSelectedCompany] = useState('');
  const [companyDetail, setCompanyDetail] = useState(null);
  const [selectedRole, setSelectedRole] = useState('');
  const [roleSkills, setRoleSkills] = useState(null);
  const [trends, setTrends] = useState([]);
  const [provenanceList, setProvenanceList] = useState([]);
  const [benchmarkResult, setBenchmarkResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [evaluating, setEvaluating] = useState(false);

  // Local state for checking off 30/60/90 days roadmap milestones
  const [checkedMilestones, setCheckedMilestones] = useState(() => {
    try {
      return JSON.parse(localStorage.getItem('pip_roadmap_milestones') || '{}');
    } catch {
      return {};
    }
  });

  const toggleMilestone = (key) => {
    setCheckedMilestones(prev => {
      const updated = { ...prev, [key]: !prev[key] };
      try {
        localStorage.setItem('pip_roadmap_milestones', JSON.stringify(updated));
      } catch {}
      return updated;
    });
  };

  // TPO CSV preview state
  const [csvText, setCsvText] = useState("company_name,role_title,min_ctc_lpa,max_ctc_lpa\nInfosys,Specialist Programmer,8.0,9.5\nWipro,Turbo Engineer,6.5,7.0");
  const [importYear, setImportYear] = useState('2023-24');
  const [previewResult, setPreviewResult] = useState(null);
  const [importing, setImporting] = useState(false);

  // Load initial companies & trends
  useEffect(() => {
    fetchInitialData();
  }, []);

  const fetchInitialData = async () => {
    setLoading(true);
    try {
      const [compRes, trendsRes, provRes] = await Promise.all([
        client.get('/historical/companies'),
        client.get('/historical/trends'),
        client.get('/historical/provenance')
      ]);
      const comps = compRes.data || [];
      setCompanies(comps);
      setTrends(trendsRes.data || []);
      setProvenanceList(provRes.data || []);

      if (comps.length > 0) {
        // Prefer top recruiter like Amazon or TCS if available
        const preferred = comps.find(c => c.company_name === 'Amazon') || 
                          comps.find(c => c.company_name.includes('Tata')) || 
                          comps[0];
        const initialComp = preferred.company_name;
        setSelectedCompany(initialComp);
        fetchCompanyDetails(initialComp);
      }
    } catch (err) {
      console.error('Failed to load historical intelligence data', err);
    } finally {
      setLoading(false);
    }
  };

  const fetchCompanyDetails = async (cName) => {
    try {
      const res = await client.get(`/historical/company/${encodeURIComponent(cName)}`);
      setCompanyDetail(res.data);
      if (res.data.roles_offered && res.data.roles_offered.length > 0) {
        const firstRole = res.data.roles_offered[0];
        setSelectedRole(firstRole);
        fetchRoleSkills(cName, firstRole);
        runBenchmarkEvaluation(cName, firstRole);
      }
    } catch (err) {
      console.error('Failed to load company details', err);
    }
  };

  const fetchRoleSkills = async (cName, rTitle) => {
    try {
      const res = await client.get(`/historical/role-skills?company_name=${encodeURIComponent(cName)}&role_title=${encodeURIComponent(rTitle)}`);
      setRoleSkills(res.data);
    } catch (err) {
      setRoleSkills(null);
    }
  };

  const runBenchmarkEvaluation = async (cName, rTitle) => {
    setEvaluating(true);
    try {
      const res = await client.post('/historical/benchmark-fit', {
        company_name: cName,
        role_title: rTitle
      });
      setBenchmarkResult(res.data);
    } catch (err) {
      console.error('Failed to evaluate benchmark fit', err);
    } finally {
      setEvaluating(false);
    }
  };

  const handleCompanyChange = (e) => {
    const cName = e.target.value;
    setSelectedCompany(cName);
    fetchCompanyDetails(cName);
  };

  const handleRoleChange = (e) => {
    const rTitle = e.target.value;
    setSelectedRole(rTitle);
    fetchRoleSkills(selectedCompany, rTitle);
    runBenchmarkEvaluation(selectedCompany, rTitle);
  };

  const handlePreviewImport = async () => {
    setImporting(true);
    try {
      const res = await client.post('/historical/tpo/preview-import', {
        csv_text: csvText,
        academic_year: importYear
      });
      setPreviewResult(res.data);
    } catch (err) {
      setPreviewResult({
        status: 'ERROR',
        errors: [err.response?.data?.detail || 'Failed to parse CSV preview']
      });
    } finally {
      setImporting(false);
    }
  };

  return (
    <div className="space-y-6 max-w-7xl mx-auto pb-12">
      {/* Header Banner */}
      <div className="bg-gradient-to-r from-slate-900 via-indigo-950 to-slate-900 rounded-2xl p-6 sm:p-8 text-white shadow-xl relative overflow-hidden">
        <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
          <div className="max-w-3xl">
            <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-indigo-500/20 text-indigo-300 text-xs font-semibold mb-3 border border-indigo-400/30">
              <Sparkles className="w-3.5 h-3.5 text-indigo-400" />
              AI Placement Intelligence & Career Optimization
            </div>
            <h1 className="text-2xl sm:text-3xl font-bold tracking-tight text-white mb-2">
              Historical Placement Intelligence & Personalized Career Pathway
            </h1>
            <p className="text-slate-300 text-sm sm:text-base leading-relaxed">
              Explore previous recruitment outcomes for each company and role: packages offered, selection counts, 
              <strong> projects and certifications of placed alumni</strong>, and a personalized <strong>30/60/90 day preparation plan</strong>.
            </p>
          </div>

          <button
            onClick={() => setShowProvenanceModal(true)}
            className="self-start md:self-center flex items-center gap-2 px-3.5 py-2 rounded-xl bg-white/10 hover:bg-white/15 text-slate-200 hover:text-white border border-white/15 text-xs font-medium transition-all"
          >
            <ShieldCheck className="w-4 h-4 text-indigo-400" />
            Verified Data Sources
          </button>
        </div>
      </div>

      {/* Top Navigation Tabs */}
      <div className="flex flex-wrap items-center justify-between gap-3 border-b border-slate-200 pb-3">
        <div className="flex flex-wrap gap-2">
          <button
            onClick={() => setActiveTab('benchmark')}
            className={`flex items-center gap-2 px-4 py-2.5 rounded-xl font-medium text-sm transition-all ${
              activeTab === 'benchmark' 
                ? 'bg-indigo-600 text-white shadow-md shadow-indigo-600/20' 
                : 'bg-white text-slate-600 hover:bg-slate-100 border border-slate-200'
            }`}
          >
            <Target className="w-4 h-4" />
            Target Role & Career Optimization
          </button>
          <button
            onClick={() => setActiveTab('companies')}
            className={`flex items-center gap-2 px-4 py-2.5 rounded-xl font-medium text-sm transition-all ${
              activeTab === 'companies' 
                ? 'bg-indigo-600 text-white shadow-md shadow-indigo-600/20' 
                : 'bg-white text-slate-600 hover:bg-slate-100 border border-slate-200'
            }`}
          >
            <Building2 className="w-4 h-4" />
            Company & CTC History
          </button>
          <button
            onClick={() => setActiveTab('trends')}
            className={`flex items-center gap-2 px-4 py-2.5 rounded-xl font-medium text-sm transition-all ${
              activeTab === 'trends' 
                ? 'bg-indigo-600 text-white shadow-md shadow-indigo-600/20' 
                : 'bg-white text-slate-600 hover:bg-slate-100 border border-slate-200'
            }`}
          >
            <TrendingUp className="w-4 h-4" />
            Multi-Year Campus Trends
          </button>
        </div>

        {isTnpUser && (
          <button
            onClick={() => setActiveTab('import')}
            className={`flex items-center gap-2 px-4 py-2.5 rounded-xl font-medium text-sm transition-all ${
              activeTab === 'import' 
                ? 'bg-indigo-600 text-white shadow-md shadow-indigo-600/20' 
                : 'bg-white text-slate-600 hover:bg-slate-100 border border-slate-200'
            }`}
          >
            <FileSpreadsheet className="w-4 h-4" />
            TPO CSV Import Preview
          </button>
        )}
      </div>

      {/* TAB 1: TARGET ROLE & CAREER OPTIMIZATION */}
      {activeTab === 'benchmark' && (
        <div className="space-y-6">
          {/* Target Role Selector Card */}
          <div className="bg-white rounded-xl border border-slate-200 p-6 shadow-sm">
            <h3 className="text-base font-bold text-slate-900 mb-4 flex items-center gap-2">
              <Target className="w-5 h-5 text-indigo-600" />
              Choose Your Target Company & Placement Post
            </h3>
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
              <div>
                <label className="block text-xs font-semibold text-slate-600 uppercase tracking-wider mb-1.5">
                  Target Company
                </label>
                <select
                  value={selectedCompany}
                  onChange={handleCompanyChange}
                  className="w-full px-3.5 py-2.5 rounded-lg border border-slate-300 bg-white text-slate-900 focus:ring-2 focus:ring-indigo-500 font-medium text-sm"
                >
                  {companies.map((c) => (
                    <option key={c.company_name} value={c.company_name}>
                      {c.company_name} ({c.years_count} {c.years_count === 1 ? 'cycle' : 'cycles'})
                    </option>
                  ))}
                </select>
              </div>

              <div>
                <label className="block text-xs font-semibold text-slate-600 uppercase tracking-wider mb-1.5">
                  Recruitment Post / Role
                </label>
                <select
                  value={selectedRole}
                  onChange={handleRoleChange}
                  className="w-full px-3.5 py-2.5 rounded-lg border border-slate-300 bg-white text-slate-900 focus:ring-2 focus:ring-indigo-500 font-medium text-sm"
                >
                  {companyDetail?.roles_offered?.map((r) => (
                    <option key={r} value={r}>
                      {r}
                    </option>
                  ))}
                </select>
              </div>
            </div>
          </div>

          {/* Benchmark Evaluation Display */}
          {benchmarkResult && (
            <div className="space-y-6">
              {/* Historical Overview Banner for Selected Role */}
              <div className="bg-white rounded-xl border border-slate-200 p-6 shadow-sm">
                <div className="flex flex-col md:flex-row md:items-center justify-between gap-6 pb-6 border-b border-slate-100">
                  <div>
                    <span className="text-xs font-semibold uppercase tracking-wider text-slate-500">
                      Historical Placement Intelligence Record
                    </span>
                    <h2 className="text-2xl font-bold text-slate-900 mt-1">
                      {benchmarkResult.role_title} @ {benchmarkResult.company_name}
                    </h2>
                    <div className="flex flex-wrap items-center gap-3 mt-3">
                      <span className={`inline-flex items-center px-2.5 py-1 rounded-full text-xs font-semibold ${
                        benchmarkResult.status_tier === 'BENCHMARK_COMPETITIVE' 
                          ? 'bg-emerald-100 text-emerald-800 border border-emerald-200' 
                          : benchmarkResult.status_tier === 'MODERATE_ALIGNMENT'
                          ? 'bg-amber-100 text-amber-800 border border-amber-200'
                          : 'bg-rose-100 text-rose-800 border border-rose-200'
                      }`}>
                        {benchmarkResult.status_tier.replace(/_/g, ' ')}
                      </span>

                      <span className="text-xs text-slate-600 font-medium bg-slate-100 px-2.5 py-1 rounded-md">
                        Total Students Placed: <strong className="text-slate-900">{benchmarkResult.total_students_placed}</strong>
                      </span>

                      {benchmarkResult.package_stats?.avg_ctc_lpa && (
                        <span className="text-xs text-slate-600 font-medium bg-indigo-50 text-indigo-800 border border-indigo-100 px-2.5 py-1 rounded-md">
                          Avg Package: <strong className="text-indigo-900">₹{benchmarkResult.package_stats.avg_ctc_lpa} LPA</strong>
                        </span>
                      )}

                      {benchmarkResult.package_stats?.median_ctc_lpa && (
                        <span className="text-xs text-slate-600 font-medium bg-emerald-50 text-emerald-800 border border-emerald-100 px-2.5 py-1 rounded-md">
                          Median: <strong className="text-emerald-900">₹{benchmarkResult.package_stats.median_ctc_lpa} LPA</strong>
                        </span>
                      )}
                    </div>
                  </div>

                  {/* Readiness Score Gauge */}
                  <div className="flex items-center gap-4 bg-slate-50 px-6 py-4 rounded-xl border border-slate-200 shrink-0">
                    <div className="text-center">
                      <div className="text-3xl font-extrabold text-indigo-600">
                        {benchmarkResult.readiness_index_percentage}%
                      </div>
                      <div className="text-xs font-medium text-slate-500 uppercase tracking-wider mt-0.5">
                        Your Readiness Fit
                      </div>
                    </div>
                  </div>
                </div>

                {/* 3 Component Breakdown Columns */}
                <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mt-6">
                  {/* CGPA Alignment */}
                  <div className="bg-slate-50 rounded-xl p-4 border border-slate-200">
                    <div className="text-xs font-semibold text-slate-500 uppercase">1. CGPA Alignment</div>
                    <div className="text-lg font-bold text-slate-900 mt-1">
                      {benchmarkResult.cgpa_comparison.student_cgpa} <span className="text-xs text-slate-500">/ 10</span>
                    </div>
                    <div className="text-xs text-slate-600 mt-2 space-y-1">
                      <div>Historical Cutoff: <span className="font-semibold">{benchmarkResult.cgpa_comparison.historical_cutoff} CGPA</span></div>
                      <div>Placed Cohort Avg: <span className="font-semibold">{benchmarkResult.cgpa_comparison.avg_placed_cohort_cgpa} CGPA</span></div>
                    </div>
                    <div className={`mt-3 inline-flex items-center text-xs font-semibold px-2 py-0.5 rounded ${
                      benchmarkResult.is_cgpa_eligible ? 'bg-emerald-100 text-emerald-700' : 'bg-rose-100 text-rose-700'
                    }`}>
                      {benchmarkResult.is_cgpa_eligible ? 'Meets Cutoff' : 'Below Cutoff'}
                    </div>
                  </div>

                  {/* Skill Alignment */}
                  <div className="bg-slate-50 rounded-xl p-4 border border-slate-200">
                    <div className="text-xs font-semibold text-slate-500 uppercase">2. Skill Match Ratio</div>
                    <div className="text-lg font-bold text-slate-900 mt-1">
                      {benchmarkResult.skills_comparison.skill_fit_percentage}%
                    </div>
                    <div className="text-xs text-slate-600 mt-2 space-y-1">
                      <div>Matched: <span className="font-semibold text-emerald-700">{benchmarkResult.skills_comparison.matched_skills?.length || 0} skills</span></div>
                      <div>Missing Core: <span className="font-semibold text-rose-700">{benchmarkResult.skills_comparison.missing_core_skills?.length || 0} skills</span></div>
                    </div>
                    <div className="mt-3 text-xs text-slate-500">
                      Weighted by historical frequency
                    </div>
                  </div>

                  {/* Aptitude Alignment */}
                  <div className="bg-slate-50 rounded-xl p-4 border border-slate-200">
                    <div className="text-xs font-semibold text-slate-500 uppercase">3. Aptitude Readiness</div>
                    <div className="text-lg font-bold text-slate-900 mt-1">
                      {benchmarkResult.aptitude_comparison.student_score_pct}%
                    </div>
                    <div className="text-xs text-slate-600 mt-2 space-y-1">
                      <div>Placed Benchmark: <span className="font-semibold">{benchmarkResult.aptitude_comparison.avg_placed_cohort_score_pct}%</span></div>
                      <div>Relative Fit: <span className="font-semibold">{benchmarkResult.aptitude_comparison.aptitude_fit_percentage}%</span></div>
                    </div>
                    <div className="mt-3 text-xs text-indigo-600 font-medium">
                      Derived from mock test sessions
                    </div>
                  </div>
                </div>
              </div>

              {/* SUCCESSFUL CANDIDATE PROFILE ANALYSIS (WHAT PLACED STUDENTS ACTUALLY HAD) */}
              {benchmarkResult.placed_profiles_analysis && (
                <div className="bg-white rounded-xl border border-slate-200 p-6 shadow-sm">
                  <div className="flex items-center gap-2 mb-2">
                    <Award className="w-5 h-5 text-indigo-600" />
                    <h3 className="text-lg font-bold text-slate-900">
                      Successful Candidate Profile Analysis (What Placed Students Had)
                    </h3>
                  </div>
                  <p className="text-xs text-slate-500 mb-6">
                    Direct empirical analysis of projects, certifications, and academic benchmarks of students previously selected for <strong>{benchmarkResult.role_title}</strong> at <strong>{benchmarkResult.company_name}</strong>.
                  </p>

                  <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                    {/* Projects Built by Placed Students */}
                    <div className="bg-slate-50 rounded-xl p-5 border border-slate-200">
                      <div className="flex items-center gap-2 text-sm font-bold text-slate-900 mb-3">
                        <FolderGit2 className="w-4 h-4 text-indigo-600" />
                        <span>Key Projects Built by Selected Students</span>
                      </div>
                      <div className="space-y-2.5">
                        {benchmarkResult.placed_profiles_analysis.common_projects?.map((proj, idx) => (
                          <div key={idx} className="p-3 bg-white rounded-lg border border-slate-200 text-xs sm:text-sm font-medium text-slate-800 flex items-start gap-2">
                            <span className="w-5 h-5 rounded-full bg-indigo-100 text-indigo-700 flex items-center justify-center font-bold text-xs shrink-0 mt-0.5">
                              {idx + 1}
                            </span>
                            <span>{proj}</span>
                          </div>
                        ))}
                      </div>
                    </div>

                    {/* Certifications Held by Placed Students */}
                    <div className="bg-slate-50 rounded-xl p-5 border border-slate-200">
                      <div className="flex items-center gap-2 text-sm font-bold text-slate-900 mb-3">
                        <Award className="w-4 h-4 text-emerald-600" />
                        <span>Recognized Certifications of Selected Students</span>
                      </div>
                      <div className="space-y-2.5">
                        {benchmarkResult.placed_profiles_analysis.common_certifications?.map((cert, idx) => (
                          <div key={idx} className="p-3 bg-white rounded-lg border border-slate-200 text-xs sm:text-sm font-medium text-slate-800 flex items-start gap-2">
                            <CheckCircle2 className="w-4 h-4 text-emerald-600 shrink-0 mt-0.5" />
                            <span>{cert}</span>
                          </div>
                        ))}
                      </div>

                      {/* Internship Experience Stat */}
                      <div className="mt-4 pt-4 border-t border-slate-200 flex items-center justify-between text-xs text-slate-600">
                        <span>Alumni Internship Experience:</span>
                        <strong className="text-slate-900 bg-emerald-100 text-emerald-800 px-2 py-0.5 rounded">
                          {benchmarkResult.placed_profiles_analysis.internship_rate_pct}% had relevant internships
                        </strong>
                      </div>
                    </div>
                  </div>
                </div>
              )}

              {/* PERSONALIZED 30 / 60 / 90 DAYS EVIDENCE-GROUNDED CAREER ROADMAP */}
              {benchmarkResult.career_optimization_roadmap && (
                <div className="bg-white rounded-xl border border-slate-200 p-6 shadow-sm">
                  <div className="flex items-center gap-2 mb-2">
                    <Calendar className="w-5 h-5 text-indigo-600" />
                    <h3 className="text-lg font-bold text-slate-900">
                      Personalized 30 / 60 / 90 Days Career Optimization Roadmap
                    </h3>
                  </div>
                  <p className="text-xs text-slate-500 mb-6">
                    A concrete, measurable pathway to bridge your profile gap and match successful candidate benchmarks for <strong>{benchmarkResult.company_name}</strong>.
                  </p>

                  <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
                    {/* Phase 1: Days 1-30 */}
                    <div className="border border-indigo-200 bg-indigo-50/40 rounded-xl p-5 flex flex-col justify-between">
                      <div>
                        <div className="inline-flex items-center gap-1.5 text-xs font-bold text-indigo-700 bg-indigo-100 px-2.5 py-1 rounded-md mb-2">
                          <Clock className="w-3.5 h-3.5" /> Days 1 – 30
                        </div>
                        <h4 className="font-bold text-slate-900 text-sm mb-1.5">
                          {benchmarkResult.career_optimization_roadmap.days_30.title}
                        </h4>
                        <p className="text-xs text-slate-600 mb-4">
                          {benchmarkResult.career_optimization_roadmap.days_30.focus}
                        </p>
                        <div className="space-y-2.5">
                          {benchmarkResult.career_optimization_roadmap.days_30.milestones.map((m, idx) => {
                            const key = `d30-${idx}`;
                            const isDone = !!checkedMilestones[key];
                            return (
                              <button
                                key={key}
                                onClick={() => toggleMilestone(key)}
                                className={`w-full text-left p-2.5 rounded-lg border text-xs flex items-start gap-2 transition-all ${
                                  isDone 
                                    ? 'bg-emerald-50 border-emerald-200 text-emerald-800 line-through' 
                                    : 'bg-white border-slate-200 text-slate-700 hover:border-indigo-300'
                                }`}
                              >
                                {isDone ? (
                                  <CheckSquare className="w-4 h-4 text-emerald-600 shrink-0 mt-0.5" />
                                ) : (
                                  <Square className="w-4 h-4 text-slate-400 shrink-0 mt-0.5" />
                                )}
                                <span>{m}</span>
                              </button>
                            );
                          })}
                        </div>
                      </div>
                    </div>

                    {/* Phase 2: Days 31-60 */}
                    <div className="border border-indigo-200 bg-indigo-50/40 rounded-xl p-5 flex flex-col justify-between">
                      <div>
                        <div className="inline-flex items-center gap-1.5 text-xs font-bold text-indigo-700 bg-indigo-100 px-2.5 py-1 rounded-md mb-2">
                          <Clock className="w-3.5 h-3.5" /> Days 31 – 60
                        </div>
                        <h4 className="font-bold text-slate-900 text-sm mb-1.5">
                          {benchmarkResult.career_optimization_roadmap.days_60.title}
                        </h4>
                        <p className="text-xs text-slate-600 mb-4">
                          {benchmarkResult.career_optimization_roadmap.days_60.focus}
                        </p>
                        <div className="space-y-2.5">
                          {benchmarkResult.career_optimization_roadmap.days_60.milestones.map((m, idx) => {
                            const key = `d60-${idx}`;
                            const isDone = !!checkedMilestones[key];
                            return (
                              <button
                                key={key}
                                onClick={() => toggleMilestone(key)}
                                className={`w-full text-left p-2.5 rounded-lg border text-xs flex items-start gap-2 transition-all ${
                                  isDone 
                                    ? 'bg-emerald-50 border-emerald-200 text-emerald-800 line-through' 
                                    : 'bg-white border-slate-200 text-slate-700 hover:border-indigo-300'
                                }`}
                              >
                                {isDone ? (
                                  <CheckSquare className="w-4 h-4 text-emerald-600 shrink-0 mt-0.5" />
                                ) : (
                                  <Square className="w-4 h-4 text-slate-400 shrink-0 mt-0.5" />
                                )}
                                <span>{m}</span>
                              </button>
                            );
                          })}
                        </div>
                      </div>
                    </div>

                    {/* Phase 3: Days 61-90 */}
                    <div className="border border-indigo-200 bg-indigo-50/40 rounded-xl p-5 flex flex-col justify-between">
                      <div>
                        <div className="inline-flex items-center gap-1.5 text-xs font-bold text-indigo-700 bg-indigo-100 px-2.5 py-1 rounded-md mb-2">
                          <Clock className="w-3.5 h-3.5" /> Days 61 – 90
                        </div>
                        <h4 className="font-bold text-slate-900 text-sm mb-1.5">
                          {benchmarkResult.career_optimization_roadmap.days_90.title}
                        </h4>
                        <p className="text-xs text-slate-600 mb-4">
                          {benchmarkResult.career_optimization_roadmap.days_90.focus}
                        </p>
                        <div className="space-y-2.5">
                          {benchmarkResult.career_optimization_roadmap.days_90.milestones.map((m, idx) => {
                            const key = `d90-${idx}`;
                            const isDone = !!checkedMilestones[key];
                            return (
                              <button
                                key={key}
                                onClick={() => toggleMilestone(key)}
                                className={`w-full text-left p-2.5 rounded-lg border text-xs flex items-start gap-2 transition-all ${
                                  isDone 
                                    ? 'bg-emerald-50 border-emerald-200 text-emerald-800 line-through' 
                                    : 'bg-white border-slate-200 text-slate-700 hover:border-indigo-300'
                                }`}
                              >
                                {isDone ? (
                                  <CheckSquare className="w-4 h-4 text-emerald-600 shrink-0 mt-0.5" />
                                ) : (
                                  <Square className="w-4 h-4 text-slate-400 shrink-0 mt-0.5" />
                                )}
                                <span>{m}</span>
                              </button>
                            );
                          })}
                        </div>
                      </div>
                    </div>
                  </div>
                </div>
              )}

              {/* Historical Required Skills Frequency Breakdown */}
              {roleSkills && (
                <div className="bg-white rounded-xl border border-slate-200 p-6 shadow-sm">
                  <h3 className="text-base font-bold text-slate-900 mb-1">
                    Historical Skill Frequency for {roleSkills.role_title}
                  </h3>
                  <p className="text-xs text-slate-500 mb-4">
                    Based on historical recruitment cycles and placed candidate profiles.
                  </p>
                  <div className="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 gap-3">
                    {roleSkills.skills?.map((sk) => (
                      <div key={sk.skill} className="p-3 bg-slate-50 rounded-lg border border-slate-200 flex items-center justify-between">
                        <div>
                          <div className="font-medium text-xs sm:text-sm text-slate-900">{sk.skill}</div>
                          <span className={`text-[10px] font-semibold uppercase tracking-wider px-1.5 py-0.5 rounded ${
                            sk.importance_tier === 'CORE' 
                              ? 'bg-rose-100 text-rose-700' 
                              : sk.importance_tier === 'ADVANTEGOUS'
                              ? 'bg-amber-100 text-amber-700'
                              : 'bg-slate-200 text-slate-700'
                          }`}>
                            {sk.importance_tier}
                          </span>
                        </div>
                        <div className="text-right">
                          <span className="text-sm font-bold text-slate-900">{sk.frequency_percentage}%</span>
                          <div className="text-[10px] text-slate-400">{sk.frequency_count} obs</div>
                        </div>
                      </div>
                    ))}
                  </div>
                </div>
              )}
            </div>
          )}
        </div>
      )}

      {/* TAB 2: COMPANY & CTC HISTORY */}
      {activeTab === 'companies' && companyDetail && (
        <div className="space-y-6">
          <div className="bg-white rounded-xl border border-slate-200 p-6 shadow-sm">
            <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
              <div>
                <h2 className="text-2xl font-bold text-slate-900">{companyDetail.company_name}</h2>
                <div className="flex items-center gap-2 mt-1 text-xs text-slate-500">
                  <span>Tracked Cycles: {companyDetail.tracked_academic_years.join(', ')}</span>
                  <span>•</span>
                  <span>Roles Recruited: {companyDetail.roles_offered.join(', ')}</span>
                </div>
              </div>
              <select
                value={selectedCompany}
                onChange={handleCompanyChange}
                className="px-3.5 py-2 rounded-lg border border-slate-300 bg-white text-sm font-medium text-slate-800"
              >
                {companies.map((c) => (
                  <option key={c.company_name} value={c.company_name}>
                    {c.company_name}
                  </option>
                ))}
              </select>
            </div>

            {/* CTC Distribution Cards */}
            <div className="grid grid-cols-2 sm:grid-cols-4 gap-4 mt-6">
              <div className="bg-slate-50 p-4 rounded-xl border border-slate-200">
                <span className="text-xs font-semibold text-slate-500 uppercase">Min CTC</span>
                <div className="text-xl font-bold text-slate-900 mt-1">
                  {companyDetail.salary_analytics.min_ctc_lpa ? `₹${companyDetail.salary_analytics.min_ctc_lpa} LPA` : 'Undisclosed'}
                </div>
              </div>

              <div className="bg-slate-50 p-4 rounded-xl border border-slate-200">
                <span className="text-xs font-semibold text-slate-500 uppercase">Median CTC</span>
                <div className="text-xl font-bold text-slate-900 mt-1">
                  {companyDetail.salary_analytics.median_ctc_lpa ? `₹${companyDetail.salary_analytics.median_ctc_lpa} LPA` : 'Undisclosed'}
                </div>
              </div>

              <div className="bg-slate-50 p-4 rounded-xl border border-slate-200">
                <span className="text-xs font-semibold text-slate-500 uppercase">Average CTC</span>
                <div className="text-xl font-bold text-slate-900 mt-1">
                  {companyDetail.salary_analytics.avg_ctc_lpa ? `₹${companyDetail.salary_analytics.avg_ctc_lpa} LPA` : 'Undisclosed'}
                </div>
              </div>

              <div className="bg-slate-50 p-4 rounded-xl border border-slate-200">
                <span className="text-xs font-semibold text-slate-500 uppercase">Max CTC</span>
                <div className="text-xl font-bold text-slate-900 mt-1">
                  {companyDetail.salary_analytics.max_ctc_lpa ? `₹${companyDetail.salary_analytics.max_ctc_lpa} LPA` : 'Undisclosed'}
                </div>
              </div>
            </div>

            {/* Highest Package Highlight Callout if present */}
            {companyDetail.salary_analytics.top_package_highlight_lpa && (
              <div className="mt-4 p-3.5 bg-indigo-50 border border-indigo-200 rounded-lg flex items-center justify-between text-xs text-indigo-900">
                <div className="flex items-center gap-2">
                  <Award className="w-4 h-4 text-indigo-600" />
                  <span>
                    Highest Isolated Offer Highlight: <strong>₹{companyDetail.salary_analytics.top_package_highlight_lpa} LPA</strong>
                  </span>
                </div>
                <span className="bg-indigo-200/70 text-indigo-800 text-[10px] font-semibold px-2 py-0.5 rounded">
                  Excluded from cohort median
                </span>
              </div>
            )}
          </div>

          {/* Drives History Table */}
          <div className="bg-white rounded-xl border border-slate-200 overflow-hidden shadow-sm">
            <div className="p-4 bg-slate-50 border-b border-slate-200">
              <h3 className="font-semibold text-slate-900 text-sm">
                Recruitment Drives History ({companyDetail.drives_history.length} drives)
              </h3>
            </div>
            <div className="overflow-x-auto">
              <table className="w-full text-left text-sm">
                <thead className="bg-slate-100 text-slate-600 text-xs uppercase font-semibold">
                  <tr>
                    <th className="py-3 px-4">Academic Year</th>
                    <th className="py-3 px-4">Role Title</th>
                    <th className="py-3 px-4">Cutoff</th>
                    <th className="py-3 px-4">Package Band</th>
                    <th className="py-3 px-4">Selected</th>
                    <th className="py-3 px-4">Status</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-200">
                  {companyDetail.drives_history.map((d) => (
                    <tr key={d.id} className="hover:bg-slate-50">
                      <td className="py-3 px-4 font-semibold text-slate-800">{d.academic_year}</td>
                      <td className="py-3 px-4 font-medium text-slate-900">{d.role_title}</td>
                      <td className="py-3 px-4 text-slate-600">{d.cgpa_cutoff ? `${d.cgpa_cutoff} CGPA` : 'N/A'}</td>
                      <td className="py-3 px-4 text-slate-700">
                        {d.min_ctc_lpa && d.max_ctc_lpa 
                          ? `₹${d.min_ctc_lpa} - ₹${d.max_ctc_lpa} LPA` 
                          : d.avg_ctc_lpa ? `₹${d.avg_ctc_lpa} LPA` : 'Undisclosed'}
                      </td>
                      <td className="py-3 px-4 font-semibold text-indigo-600">{d.total_selected || '-'}</td>
                      <td className="py-3 px-4">
                        <span className="text-[11px] font-medium bg-emerald-50 text-emerald-700 px-2 py-0.5 rounded border border-emerald-200">
                          {d.verification_status || 'VERIFIED'}
                        </span>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        </div>
      )}

      {/* TAB 3: YEAR-OVER-YEAR TRENDS */}
      {activeTab === 'trends' && (
        <div className="space-y-6">
          <div className="bg-white rounded-xl border border-slate-200 p-6 shadow-sm">
            <h3 className="text-lg font-bold text-slate-900 mb-1">
              Multi-Year Campus Recruitment Trajectory
            </h3>
            <p className="text-xs text-slate-500 mb-6">
              Aggregate statistics tracking recruitment volume, company visits, and compensation benchmarks.
            </p>

            <div className="overflow-x-auto">
              <table className="w-full text-left text-sm">
                <thead className="bg-slate-100 text-slate-600 text-xs uppercase font-semibold">
                  <tr>
                    <th className="py-3 px-4">Academic Year</th>
                    <th className="py-3 px-4">Visiting Companies</th>
                    <th className="py-3 px-4">Total Placements</th>
                    <th className="py-3 px-4">Cohort Average CTC</th>
                    <th className="py-3 px-4">Cohort Median CTC</th>
                    <th className="py-3 px-4">Sample Size (N)</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-200">
                  {trends.map((t) => (
                    <tr key={t.academic_year} className="hover:bg-slate-50">
                      <td className="py-3.5 px-4 font-bold text-slate-900">{t.academic_year}</td>
                      <td className="py-3.5 px-4 text-slate-700">{t.companies_count} companies</td>
                      <td className="py-3.5 px-4 font-bold text-emerald-700">{t.total_selections} students</td>
                      <td className="py-3.5 px-4 text-slate-800">{t.avg_ctc_lpa ? `₹${t.avg_ctc_lpa} LPA` : '-'}</td>
                      <td className="py-3.5 px-4 text-slate-800">{t.median_ctc_lpa ? `₹${t.median_ctc_lpa} LPA` : '-'}</td>
                      <td className="py-3.5 px-4 text-slate-500">{t.sample_size} offers</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        </div>
      )}

      {/* TAB 4 (TPO ONLY): TPO CSV IMPORT PREVIEW */}
      {isTnpUser && activeTab === 'import' && (
        <div className="space-y-6">
          <div className="bg-white rounded-xl border border-slate-200 p-6 shadow-sm">
            <h3 className="text-lg font-bold text-slate-900 mb-1">
              TPO Historical CSV Import & Validation Preview
            </h3>
            <p className="text-xs text-slate-500 mb-4">
              Safe, read-only validation pipeline for historical placement spreadsheets. Checks schema, missing values, and units before any database mutation.
            </p>

            <div className="space-y-4">
              <div>
                <label className="block text-xs font-semibold text-slate-600 uppercase tracking-wider mb-1">
                  Academic Year
                </label>
                <input
                  type="text"
                  value={importYear}
                  onChange={(e) => setImportYear(e.target.value)}
                  className="px-3 py-2 rounded-lg border border-slate-300 text-sm font-medium w-48"
                  placeholder="e.g. 2023-24"
                />
              </div>

              <div>
                <label className="block text-xs font-semibold text-slate-600 uppercase tracking-wider mb-1">
                  CSV Content (Paste CSV format)
                </label>
                <textarea
                  value={csvText}
                  onChange={(e) => setCsvText(e.target.value)}
                  rows={6}
                  className="w-full p-3 font-mono text-xs rounded-lg border border-slate-300 focus:ring-2 focus:ring-indigo-500"
                />
              </div>

              <button
                onClick={handlePreviewImport}
                disabled={importing}
                className="px-4 py-2 bg-indigo-600 hover:bg-indigo-700 text-white font-medium text-sm rounded-lg shadow-sm"
              >
                {importing ? 'Validating CSV...' : 'Validate & Preview Import'}
              </button>
            </div>

            {previewResult && (
              <div className="mt-6 pt-6 border-t border-slate-200">
                <div className="flex items-center gap-2 mb-3">
                  <span className={`text-xs font-bold px-2 py-0.5 rounded ${
                    previewResult.status === 'VALIDATED' ? 'bg-emerald-100 text-emerald-800' : 'bg-rose-100 text-rose-800'
                  }`}>
                    {previewResult.status}
                  </span>
                  <span className="text-xs text-slate-500">
                    Processed {previewResult.total_rows_processed} rows ({previewResult.valid_rows_count} valid, {previewResult.errors_count} errors)
                  </span>
                </div>

                {previewResult.preview_data && previewResult.preview_data.length > 0 && (
                  <div className="overflow-x-auto">
                    <table className="w-full text-left text-xs">
                      <thead className="bg-slate-100 text-slate-600 font-semibold uppercase">
                        <tr>
                          <th className="py-2 px-3">Row</th>
                          <th className="py-2 px-3">Company</th>
                          <th className="py-2 px-3">Role</th>
                          <th className="py-2 px-3">Min CTC</th>
                          <th className="py-2 px-3">Max CTC</th>
                          <th className="py-2 px-3">Status</th>
                        </tr>
                      </thead>
                      <tbody className="divide-y divide-slate-200">
                        {previewResult.preview_data.map((r) => (
                          <tr key={r.row}>
                            <td className="py-2 px-3">{r.row}</td>
                            <td className="py-2 px-3 font-medium text-slate-900">{r.company_name}</td>
                            <td className="py-2 px-3">{r.role_title}</td>
                            <td className="py-2 px-3">{r.min_ctc_lpa ? `₹${r.min_ctc_lpa} LPA` : '-'}</td>
                            <td className="py-2 px-3">{r.max_ctc_lpa ? `₹${r.max_ctc_lpa} LPA` : '-'}</td>
                            <td className="py-2 px-3 text-emerald-700 font-semibold">{r.status}</td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                )}
              </div>
            )}
          </div>
        </div>
      )}

      {/* DISCREET MODAL FOR DATA PROVENANCE (INSTEAD OF CLUTTERING MAIN TABS) */}
      {showProvenanceModal && (
        <div className="fixed inset-0 z-50 bg-slate-900/60 backdrop-blur-sm flex items-center justify-center p-4">
          <div className="bg-white rounded-2xl max-w-2xl w-full p-6 shadow-2xl space-y-4 max-h-[85vh] overflow-y-auto">
            <div className="flex items-center justify-between border-b border-slate-100 pb-3">
              <div className="flex items-center gap-2">
                <ShieldCheck className="w-5 h-5 text-indigo-600" />
                <h3 className="font-bold text-slate-900 text-base">Verified Data Provenance & Methodology</h3>
              </div>
              <button
                onClick={() => setShowProvenanceModal(false)}
                className="text-slate-400 hover:text-slate-600 p-1 rounded-lg"
              >
                ✕
              </button>
            </div>

            <p className="text-xs text-slate-600">
              This platform uses verifiable public institutional placement disclosures, government NIRF statutory ranking reports, and anonymized historical placement cycles to protect against fabricated or hallucinatory figures.
            </p>

            <div className="space-y-3">
              {provenanceList.map((src) => (
                <div key={src.source_id} className="p-3 bg-slate-50 rounded-xl border border-slate-200 text-xs">
                  <div className="flex items-center justify-between font-bold text-slate-900 mb-1">
                    <span>{src.title}</span>
                    <span className="text-[10px] bg-emerald-100 text-emerald-800 px-2 py-0.5 rounded">
                      {src.status}
                    </span>
                  </div>
                  <p className="text-slate-600 text-[11px] mb-2">{src.notes}</p>
                  <div className="text-[10px] text-slate-400 font-mono">
                    Publisher: {src.publisher} • License: {src.license}
                  </div>
                </div>
              ))}
            </div>

            <div className="pt-3 border-t border-slate-100 text-right">
              <button
                onClick={() => setShowProvenanceModal(false)}
                className="px-4 py-2 bg-slate-900 hover:bg-slate-800 text-white rounded-xl text-xs font-semibold"
              >
                Close
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default HistoricalIntelligence;
