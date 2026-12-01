import React, { useEffect, useState, useContext, useRef } from 'react';
import { Link } from 'react-router-dom';
import { AuthContext } from '../context/AuthContext';
import client from '../api/client';
import { PageHeader } from '../components/ui/PageHeader';
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from '../components/ui/Card';
import { Badge } from '../components/ui/Badge';
import { Button } from '../components/ui/Button';
import { LoadingState } from '../components/ui/LoadingState';
import { EmptyState, ErrorState } from '../components/ui/States';
import { Alert } from '../components/ui/Alert';
import { Modal } from '../components/ui/Modal';
import { Input } from '../components/ui/Input';
import { FileText, UserCircle, Upload, CheckCircle2, AlertTriangle, X, FileUp, ShieldAlert, RefreshCw, Send, Plus } from 'lucide-react';

const StudentProfile = () => {
  const { user, fetchUser } = useContext(AuthContext);
  const [loading, setLoading] = useState(true);
  const [profile, setProfile] = useState(null);
  const [error, setError] = useState(null);
  const [isCheckingStatus, setIsCheckingStatus] = useState(false);
  const [statusCheckMessage, setStatusCheckMessage] = useState(null);

  // Profile Linking State (for unlinked students)
  const [linkFullName, setLinkFullName] = useState('');
  const [linkRollNumber, setLinkRollNumber] = useState('');
  const [linkBranch, setLinkBranch] = useState('Computer Science');
  const [linkCgpa, setLinkCgpa] = useState('');
  const [linkSubmitting, setLinkSubmitting] = useState(false);
  const [linkError, setLinkError] = useState(null);

  // Manual Skill Management State
  const [newSkillInput, setNewSkillInput] = useState('');
  const [addingSkill, setAddingSkill] = useState(false);
  const [removingSkill, setRemovingSkill] = useState(null);
  const [skillActionError, setSkillActionError] = useState(null);

  // File Upload State
  const [selectedFile, setSelectedFile] = useState(null);
  const [fileError, setFileError] = useState(null);
  const [uploading, setUploading] = useState(false);
  const [uploadSuccess, setUploadSuccess] = useState(false);
  const [isWarningModalOpen, setIsWarningModalOpen] = useState(false);
  
  const fileInputRef = useRef(null);

  const fetchProfile = async () => {
    if (!user?.roll_number) {
      setLoading(false);
      return;
    }
    try {
      setLoading(true);
      setError(null);
      const res = await client.get('/student/profile');
      setProfile(res.data);
    } catch (err) {
      if (err.response?.status === 404) {
        setProfile(null);
      } else {
        setError(err.response?.data?.detail || "Failed to load profile data.");
      }
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchProfile();
  }, [user?.roll_number]);

  const handleRefreshStatus = async () => {
    setIsCheckingStatus(true);
    setStatusCheckMessage(null);
    try {
      if (fetchUser) {
        await fetchUser();
      }
      if (!user?.roll_number) {
        setStatusCheckMessage("Account status refreshed. Your account is still awaiting T&P approval. Please contact the placement office if you have already submitted your details.");
      }
    } catch (err) {
      setStatusCheckMessage("Unable to refresh account status at this time. Please check your network connection.");
    } finally {
      setIsCheckingStatus(false);
    }
  };

  const handleFileChange = (e) => {
    setFileError(null);
    setUploadSuccess(false);
    const file = e.target.files[0];
    if (!file) return;

    if (file.type !== "application/pdf" && !file.name.toLowerCase().endsWith('.pdf')) {
      setFileError("Only PDF files are allowed.");
      setSelectedFile(null);
      return;
    }

    if (file.size > 5 * 1024 * 1024) {
      setFileError("File exceeds 5MB limit.");
      setSelectedFile(null);
      return;
    }

    setSelectedFile(file);
  };

  const handleClearFile = () => {
    setSelectedFile(null);
    setFileError(null);
    setUploadSuccess(false);
    if (fileInputRef.current) {
      fileInputRef.current.value = "";
    }
  };

  const executeUpload = async () => {
    if (!selectedFile) return;
    if (!user?.roll_number) {
      setFileError("Your account is not linked to an official student roll number. Please contact the T&P office.");
      return;
    }
    setIsWarningModalOpen(false);
    setUploading(true);
    setFileError(null);
    setUploadSuccess(false);

    try {
      const formData = new FormData();
      formData.append("roll_number", user.roll_number);
      formData.append("file", selectedFile);

      await client.post('/student/parse-resume', formData, {
        headers: {
          'Content-Type': 'multipart/form-data',
        },
      });

      setUploadSuccess(true);
      handleClearFile();
      await fetchProfile(); // Refresh profile data
    } catch (err) {
      setFileError(err.response?.data?.detail || "Failed to upload and parse resume.");
    } finally {
      setUploading(false);
    }
  };

  const handleUploadClick = () => {
    if (profile) {
      setIsWarningModalOpen(true);
    } else {
      executeUpload();
    }
  };

  const handleLinkSubmit = async (e) => {
    e.preventDefault();
    setLinkError(null);
    setLinkSubmitting(true);
    try {
      await client.post('/student/link-profile', {
        roll_number: linkRollNumber.trim().toUpperCase(),
        full_name: linkFullName.trim(),
        branch: linkBranch.trim(),
        cgpa: linkCgpa ? parseFloat(linkCgpa) : undefined,
      });
      if (fetchUser) {
        await fetchUser();
      }
    } catch (err) {
      setLinkError(err.response?.data?.detail || "Failed to submit academic details. Please try again.");
    } finally {
      setLinkSubmitting(false);
    }
  };

  const handleAddSkill = async (skillToAdd) => {
    const targetSkill = (typeof skillToAdd === 'string' ? skillToAdd : newSkillInput).trim();
    if (!targetSkill) return;
    setAddingSkill(true);
    setSkillActionError(null);
    try {
      const res = await client.post('/student/skills', { skill: targetSkill });
      setProfile(res.data);
      setNewSkillInput('');
    } catch (err) {
      setSkillActionError(err.response?.data?.detail || "Failed to add skill.");
    } finally {
      setAddingSkill(false);
    }
  };

  const handleRemoveSkill = async (skillToRemove) => {
    setRemovingSkill(skillToRemove);
    setSkillActionError(null);
    try {
      const res = await client.delete(`/student/skills/${encodeURIComponent(skillToRemove)}`);
      setProfile(res.data);
    } catch (err) {
      setSkillActionError(err.response?.data?.detail || "Failed to remove skill.");
    } finally {
      setRemovingSkill(null);
    }
  };

  if (loading) return <LoadingState message="Loading profile..." />;
  if (error) return <ErrorState message={error} onRetry={fetchProfile} />;

  if (user?.role === 'student' && !user?.roll_number) {
    return (
      <div className="space-y-6 pb-8">
        <PageHeader
          title="Complete Student Profile"
          description="Submit your academic details to link your account and request T&P verification."
        />

        <Card className="max-w-2xl mx-auto border-indigo-200 bg-white shadow-sm">
          <CardHeader>
            <div className="w-12 h-12 bg-indigo-100 rounded-xl flex items-center justify-center mb-2">
              <UserCircle className="w-6 h-6 text-indigo-600" />
            </div>
            <CardTitle className="text-xl text-slate-900">
              Link Your Academic Details
            </CardTitle>
            <CardDescription className="text-slate-600">
              Enter your college roll number and academic information. This record will be submitted to the T&P department for verification.
            </CardDescription>
          </CardHeader>
          <CardContent className="space-y-5">
            {linkError && (
              <Alert variant="error">
                {linkError}
              </Alert>
            )}

            <form onSubmit={handleLinkSubmit} className="space-y-4">
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                <Input
                  label="Full Name"
                  type="text"
                  required
                  placeholder="e.g. Rahul Sharma"
                  value={linkFullName}
                  onChange={(e) => setLinkFullName(e.target.value)}
                />
                <Input
                  label="Roll Number / Admission No."
                  type="text"
                  required
                  placeholder="e.g. 21CS042"
                  value={linkRollNumber}
                  onChange={(e) => setLinkRollNumber(e.target.value)}
                  hint="Must match your college ID"
                />
              </div>

              <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                <div>
                  <label className="block text-sm font-medium text-slate-700 mb-1">
                    Branch / Department
                  </label>
                  <select
                    value={linkBranch}
                    onChange={(e) => setLinkBranch(e.target.value)}
                    className="flex w-full rounded-md border border-slate-300 bg-white px-3 py-2 text-sm text-slate-800 focus:outline-none focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500"
                  >
                    <option value="Computer Science">Computer Science & Engineering</option>
                    <option value="Information Technology">Information Technology</option>
                    <option value="Electronics">Electronics & Communication</option>
                    <option value="Electrical">Electrical Engineering</option>
                    <option value="Mechanical">Mechanical Engineering</option>
                    <option value="Civil">Civil Engineering</option>
                    <option value="Other">Other / General</option>
                  </select>
                </div>
                <Input
                  label="Current CGPA (optional)"
                  type="number"
                  step="0.01"
                  min="0"
                  max="10"
                  placeholder="e.g. 8.5"
                  value={linkCgpa}
                  onChange={(e) => setLinkCgpa(e.target.value)}
                />
              </div>

              <div className="bg-slate-50 p-3 rounded-lg border border-slate-200 text-xs text-slate-600">
                Registered account: <span className="font-semibold text-slate-800">{user?.email}</span>
              </div>

              <Button
                type="submit"
                isLoading={linkSubmitting}
                className="w-full py-2.5"
              >
                <Send className="w-4 h-4 mr-2" />
                Submit Academic Profile
              </Button>
            </form>

            <div className="pt-2 border-t border-slate-100 flex items-center justify-between text-xs text-slate-500">
              <span>Already submitted?</span>
              <button
                type="button"
                onClick={handleRefreshStatus}
                disabled={isCheckingStatus}
                className="text-indigo-600 hover:underline flex items-center gap-1 font-medium"
              >
                <RefreshCw className="w-3.5 h-3.5" />
                Refresh Status
              </button>
            </div>
          </CardContent>
        </Card>
      </div>
    );
  }

  return (
    <div className="space-y-6 pb-8">
      <PageHeader 
        title="Student Profile" 
        description="Manage your academic details, skills, and resume." 
      />

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Left Column: Academic Profile */}
        <div className="lg:col-span-2 space-y-6">
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <UserCircle className="w-5 h-5 text-indigo-600" />
                Academic Details
              </CardTitle>
            </CardHeader>
            <CardContent>
              {profile ? (
                <div className="space-y-6">
                  <div className="grid grid-cols-1 sm:grid-cols-2 gap-y-4 gap-x-6">
                    <div>
                      <p className="text-sm font-medium text-slate-500">Official Name</p>
                      <p className="text-base font-medium text-slate-900 mt-1">{profile.official_name}</p>
                    </div>
                    <div>
                      <p className="text-sm font-medium text-slate-500">Roll Number</p>
                      <p className="text-base font-medium text-slate-900 mt-1">{profile.roll_number}</p>
                    </div>
                    <div>
                      <p className="text-sm font-medium text-slate-500">Branch</p>
                      <p className="text-base font-medium text-slate-900 mt-1">{profile.branch}</p>
                    </div>
                    <div>
                      <p className="text-sm font-medium text-slate-500">Official CGPA</p>
                      <p className="text-base font-medium text-slate-900 mt-1">{profile.official_cgpa.toFixed(2)}</p>
                    </div>
                    <div>
                      <p className="text-sm font-medium text-slate-500">Verification Status</p>
                      <div className="mt-1">
                        {profile.is_verified ? (
                          <Badge variant="success" className="inline-flex items-center gap-1">
                            <CheckCircle2 className="w-3 h-3" /> Verified
                          </Badge>
                        ) : (
                          <Badge variant="warning" className="inline-flex items-center gap-1">
                            <AlertTriangle className="w-3 h-3" /> Pending Review
                          </Badge>
                        )}
                      </div>
                    </div>
                  </div>
                  
                  <div className="pt-6 border-t border-slate-100 space-y-4">
                    <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-1">
                      <div>
                        <p className="text-sm font-semibold text-slate-900">Your Technical Skills</p>
                        <p className="text-xs text-slate-500">Skills are mapped for job recommendations, mock tests, and readiness tracking.</p>
                      </div>
                    </div>

                    {skillActionError && (
                      <Alert variant="error" className="py-2 text-xs">
                        {skillActionError}
                      </Alert>
                    )}

                    <form onSubmit={(e) => { e.preventDefault(); handleAddSkill(); }} className="flex gap-2">
                      <Input
                        placeholder="Add a skill (e.g. React, FastAPI, Docker, Git)..."
                        value={newSkillInput}
                        onChange={(e) => setNewSkillInput(e.target.value)}
                        className="text-sm"
                      />
                      <Button
                        type="submit"
                        isLoading={addingSkill}
                        disabled={!newSkillInput.trim()}
                        className="shrink-0"
                      >
                        <Plus className="w-4 h-4 mr-1" />
                        Add Skill
                      </Button>
                    </form>

                    {/* Quick suggestion chips */}
                    <div className="flex items-center gap-1.5 flex-wrap text-xs text-slate-500">
                      <span className="font-medium text-slate-400">Popular:</span>
                      {["React", "FastAPI", "Git", "PostgreSQL", "Docker", "MongoDB", "Node.js"]
                        .filter(s => !profile.skills?.some(ps => ps.toLowerCase() === s.toLowerCase()))
                        .slice(0, 5)
                        .map((sug) => (
                          <button
                            key={sug}
                            type="button"
                            onClick={() => handleAddSkill(sug)}
                            disabled={addingSkill}
                            className="px-2 py-0.5 rounded-full bg-slate-100 hover:bg-indigo-50 hover:text-indigo-600 text-slate-600 transition-colors border border-slate-200"
                          >
                            + {sug}
                          </button>
                        ))}
                    </div>

                    <div className="pt-2">
                      {profile.skills && profile.skills.length > 0 ? (
                        <div className="flex flex-wrap gap-2">
                          {profile.skills.map((skill, idx) => (
                            <span
                              key={idx}
                              className="inline-flex items-center gap-1.5 px-3 py-1 rounded-md bg-indigo-50 text-indigo-700 text-sm font-medium border border-indigo-100 group"
                            >
                              <span>{skill}</span>
                              <button
                                type="button"
                                onClick={() => handleRemoveSkill(skill)}
                                disabled={removingSkill === skill}
                                className="text-indigo-400 hover:text-rose-600 transition-colors p-0.5 rounded focus:outline-none"
                                title={`Remove ${skill}`}
                              >
                                <X className="w-3.5 h-3.5" />
                              </button>
                            </span>
                          ))}
                        </div>
                      ) : (
                        <p className="text-sm text-slate-500 italic">No skills added yet. Type a skill above or upload your resume.</p>
                      )}
                    </div>
                  </div>
                </div>
              ) : (
                <EmptyState 
                  icon={UserCircle}
                  title="No Profile Data"
                  description="Your profile data hasn't been generated yet. Please upload your resume to extract and sync your profile."
                />
              )}
            </CardContent>
          </Card>

          {/* Parsed Resume Preview Section (Compact) */}
          {profile?.resume_text && (
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <FileText className="w-5 h-5 text-indigo-600" />
                  Extracted Resume Text
                </CardTitle>
                <CardDescription>Raw text extracted by the AI parser</CardDescription>
              </CardHeader>
              <CardContent>
                <div className="bg-slate-50 p-4 rounded-md border border-slate-200 h-48 overflow-y-auto">
                  <p className="text-sm text-slate-600 whitespace-pre-wrap font-mono">
                    {profile.resume_text}
                  </p>
                </div>
              </CardContent>
            </Card>
          )}
        </div>

        {/* Right Column: Upload Section */}
        <div className="space-y-6">
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <Upload className="w-5 h-5 text-indigo-600" />
                Upload Resume
              </CardTitle>
              <CardDescription>
                Upload your latest PDF resume to update your parsed profile and skills.
              </CardDescription>
            </CardHeader>
            <CardContent>
              {uploadSuccess && (
                <Alert variant="success" className="mb-6">
                  Profile updated and verified successfully.
                </Alert>
              )}

              {fileError && (
                <Alert variant="error" className="mb-6">
                  {fileError}
                </Alert>
              )}

              <div className="space-y-4">
                <div 
                  className={`border-2 border-dashed rounded-lg p-6 flex flex-col items-center justify-center text-center transition-colors
                    ${selectedFile ? 'border-indigo-300 bg-indigo-50/30' : 'border-slate-200 bg-slate-50 hover:bg-slate-100'}
                  `}
                >
                  {selectedFile ? (
                    <div className="w-full flex flex-col items-center">
                      <FileUp className="w-8 h-8 text-indigo-500 mb-2" />
                      <p className="text-sm font-medium text-slate-700 truncate max-w-full px-4">
                        {selectedFile.name}
                      </p>
                      <p className="text-xs text-slate-500 mt-1 mb-4">
                        {(selectedFile.size / (1024 * 1024)).toFixed(2)} MB
                      </p>
                      <button 
                        onClick={handleClearFile}
                        disabled={uploading}
                        className="text-xs font-medium text-rose-600 hover:text-rose-700 flex items-center gap-1 disabled:opacity-50"
                      >
                        <X className="w-3 h-3" /> Remove File
                      </button>
                    </div>
                  ) : (
                    <>
                      <FileText className="w-8 h-8 text-slate-400 mb-2" />
                      <p className="text-sm font-medium text-slate-700 mb-1">Select a PDF file</p>
                      <p className="text-xs text-slate-500 mb-4">Max size: 5MB</p>
                      <Button 
                        variant="secondary" 
                        size="sm" 
                        onClick={() => fileInputRef.current?.click()}
                      >
                        Browse Files
                      </Button>
                    </>
                  )}
                  
                  <input
                    type="file"
                    ref={fileInputRef}
                    accept="application/pdf"
                    className="hidden"
                    onChange={handleFileChange}
                    disabled={uploading}
                  />
                </div>

                <Button 
                  className="w-full"
                  disabled={!selectedFile || uploading}
                  isLoading={uploading}
                  onClick={handleUploadClick}
                >
                  {uploading ? "Parsing Resume..." : (profile ? "Update Profile" : "Upload & Parse")}
                </Button>
              </div>
            </CardContent>
          </Card>
        </div>
      </div>

      <Modal
        isOpen={isWarningModalOpen}
        onClose={() => setIsWarningModalOpen(false)}
        title="Update Profile"
      >
        <div className="space-y-4">
          <p className="text-sm text-slate-600">
            Uploading a new resume will overwrite your currently stored profile text, extracted skills, and potentially alter your verification status.
          </p>
          <div className="flex justify-end gap-3 pt-4 border-t border-slate-100">
            <Button variant="secondary" onClick={() => setIsWarningModalOpen(false)}>
              Cancel
            </Button>
            <Button onClick={executeUpload}>
              Yes, Upload
            </Button>
          </div>
        </div>
      </Modal>

    </div>
  );
};

export default StudentProfile;
