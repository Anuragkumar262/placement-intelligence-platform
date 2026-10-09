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
import { FileText, UserCircle, Upload, CheckCircle2, AlertTriangle, X, FileUp, ShieldAlert, RefreshCw } from 'lucide-react';

const StudentProfile = () => {
  const { user, fetchUser } = useContext(AuthContext);
  const [loading, setLoading] = useState(true);
  const [profile, setProfile] = useState(null);
  const [error, setError] = useState(null);
  const [isCheckingStatus, setIsCheckingStatus] = useState(false);
  const [statusCheckMessage, setStatusCheckMessage] = useState(null);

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

  if (loading) return <LoadingState message="Loading profile..." />;
  if (error) return <ErrorState message={error} onRetry={fetchProfile} />;

  if (user?.role === 'student' && !user?.roll_number) {
    return (
      <div className="space-y-6 pb-8">
        <PageHeader
          title="Student Profile"
          description="Manage your academic details, skills, and resume."
        />

        <Card className="max-w-2xl mx-auto border-amber-200 bg-amber-50/20">
          <CardHeader>
            <div className="w-12 h-12 bg-amber-100 rounded-xl flex items-center justify-center mb-2">
              <ShieldAlert className="w-6 h-6 text-amber-600" />
            </div>
            <CardTitle className="text-xl text-slate-900">
              Account Awaiting Official T&P Linking
            </CardTitle>
            <CardDescription className="text-slate-600">
              Your registered user account is not yet associated with an official student roll number.
            </CardDescription>
          </CardHeader>
          <CardContent className="space-y-5">
            <div className="bg-white p-4 rounded-lg border border-amber-200 text-sm text-slate-700 space-y-2">
              <p className="font-medium text-slate-900">Action Required Before Proceeding</p>
              <p>
                To maintain verified placement eligibility and academic records, student accounts must be officially linked by the Training & Placement (T&P) administration team before resume processing, test assessments, or job applications can proceed.
              </p>
            </div>

            <div className="bg-slate-50 p-4 rounded-lg border border-slate-200 text-sm space-y-2">
              <p className="font-medium text-slate-900">Registered Account Information</p>
              <p className="text-slate-600"><span className="text-slate-500">Email:</span> <span className="font-mono text-slate-800">{user?.email}</span></p>
              <p className="text-slate-600"><span className="text-slate-500">Status:</span> <Badge variant="warning">Pending T&P Link</Badge></p>
            </div>

            <div className="text-sm text-slate-600">
              <p>
                Please contact the college <strong>Training & Placement (T&P) Office</strong> with your registered email (<span className="font-mono text-slate-800">{user?.email}</span>) so the administration can link your account to your official student record.
              </p>
            </div>

            {statusCheckMessage && (
              <Alert variant="info">
                {statusCheckMessage}
              </Alert>
            )}

            <div className="flex flex-col sm:flex-row gap-3 pt-2">
              <Button
                onClick={handleRefreshStatus}
                isLoading={isCheckingStatus}
                className="flex-1"
              >
                <RefreshCw className="w-4 h-4 mr-2" />
                Check Link Status
              </Button>
              <Link to="/student" className="flex-1">
                <Button variant="secondary" className="w-full">
                  Back to Dashboard
                </Button>
              </Link>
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
                  
                  <div className="pt-6 border-t border-slate-100">
                    <p className="text-sm font-medium text-slate-500 mb-3">Extracted Skills</p>
                    {profile.skills && profile.skills.length > 0 ? (
                      <div className="flex flex-wrap gap-2">
                        {profile.skills.map((skill, idx) => (
                          <Badge key={idx} variant="primary" className="px-2.5 py-1">
                            {skill}
                          </Badge>
                        ))}
                      </div>
                    ) : (
                      <p className="text-sm text-slate-500 italic">No skills extracted.</p>
                    )}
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
