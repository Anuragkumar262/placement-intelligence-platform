import React, { useState, useRef } from 'react';
import { useNavigate } from 'react-router-dom';
import { UploadCloud, FileType, AlertCircle, CheckCircle, X, Trash2, ArrowRight } from 'lucide-react';
import client from '../api/client';
import { PageHeader } from '../components/ui/PageHeader';
import { Card, CardContent } from '../components/ui/Card';
import { ErrorState } from '../components/ui/States';

const MAX_FILE_SIZE = 2 * 1024 * 1024; // 2MB

const TnpCsvUpload = () => {
  const navigate = useNavigate();
  const fileInputRef = useRef(null);
  
  const [file, setFile] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [successMsg, setSuccessMsg] = useState(null);

  const handleFileChange = (e) => {
    setError(null);
    setSuccessMsg(null);
    const selected = e.target.files[0];
    
    if (!selected) {
      setFile(null);
      return;
    }

    if (!selected.name.toLowerCase().endsWith('.csv')) {
      setError("Invalid file type. Only CSV files are allowed.");
      setFile(null);
      return;
    }

    if (selected.size === 0) {
      setError("The selected file is empty.");
      setFile(null);
      return;
    }

    if (selected.size > MAX_FILE_SIZE) {
      setError("File is too large. Maximum allowed size is 2 MB.");
      setFile(null);
      return;
    }

    setFile(selected);
  };

  const handleClear = () => {
    setFile(null);
    setError(null);
    setSuccessMsg(null);
    if (fileInputRef.current) {
      fileInputRef.current.value = '';
    }
  };

  const handleUpload = async () => {
    if (!file) {
      setError("Please select a file to upload.");
      return;
    }

    setLoading(true);
    setError(null);
    setSuccessMsg(null);

    const formData = new FormData();
    formData.append('file', file);

    try {
      const response = await client.post('/tnp/upload-csv', formData, {
        headers: {
          'Content-Type': 'multipart/form-data',
        },
      });
      
      setSuccessMsg(response.data.message || "Upload successful.");
      setFile(null);
      if (fileInputRef.current) {
        fileInputRef.current.value = '';
      }
    } catch (err) {
      if (err.response?.status === 401 || err.response?.status === 403) {
        setError('Unauthorized access. Only T&P Administrators can upload data.');
      } else {
        setError(err.response?.data?.detail || 'An unexpected error occurred during upload.');
      }
    } finally {
      setLoading(false);
    }
  };

  const formatFileSize = (bytes) => {
    if (bytes === 0) return '0 Bytes';
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
  };

  return (
    <div className="space-y-6 pb-12 max-w-4xl mx-auto">
      <PageHeader 
        title="Upload Student Data" 
        description="Upload verified student academic and profile data for placement analytics."
      />

      {error && (
        <div className="bg-rose-50 border border-rose-200 rounded-lg p-4 flex gap-3 items-start">
          <AlertCircle className="w-5 h-5 text-rose-600 shrink-0 mt-0.5" />
          <div className="text-sm text-rose-700 font-medium">
            {error}
          </div>
        </div>
      )}

      {successMsg && (
        <div className="bg-emerald-50 border border-emerald-200 rounded-lg p-6 shadow-sm flex flex-col items-center text-center space-y-4">
          <div className="w-12 h-12 bg-emerald-100 rounded-full flex items-center justify-center">
            <CheckCircle className="w-6 h-6 text-emerald-600" />
          </div>
          <div>
            <h3 className="text-lg font-bold text-emerald-900 mb-1">Upload Successful</h3>
            <p className="text-sm text-emerald-700">{successMsg}</p>
          </div>
          <div className="pt-2 flex gap-3">
            <button 
              onClick={() => setSuccessMsg(null)}
              className="px-4 py-2 bg-white border border-emerald-200 text-emerald-700 rounded-lg text-sm font-medium hover:bg-emerald-50 transition-colors"
            >
              Upload Another
            </button>
            <button 
              onClick={() => navigate('/tnp')}
              className="px-4 py-2 bg-emerald-600 text-white rounded-lg text-sm font-medium hover:bg-emerald-700 transition-colors inline-flex items-center gap-2"
            >
              View Readiness Dashboard
              <ArrowRight className="w-4 h-4" />
            </button>
          </div>
        </div>
      )}

      {!successMsg && (
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
          {/* Main Upload Area */}
          <div className="md:col-span-2 space-y-4">
            <Card>
              <CardContent className="p-6 sm:p-8">
                <div 
                  className={`border-2 border-dashed rounded-xl p-8 text-center transition-colors ${
                    file ? 'border-indigo-200 bg-indigo-50/50' : 'border-slate-200 hover:border-indigo-300 hover:bg-slate-50'
                  }`}
                >
                  <input
                    type="file"
                    accept=".csv"
                    className="hidden"
                    ref={fileInputRef}
                    onChange={handleFileChange}
                    disabled={loading}
                  />
                  
                  {!file ? (
                    <div className="flex flex-col items-center space-y-4">
                      <div className="w-14 h-14 bg-indigo-50 rounded-full flex items-center justify-center">
                        <UploadCloud className="w-7 h-7 text-indigo-500" />
                      </div>
                      <div>
                        <h4 className="text-base font-semibold text-slate-900 mb-1">Select a CSV file to upload</h4>
                        <p className="text-sm text-slate-500 max-w-sm mx-auto">
                          Choose a valid CSV file containing the official student master data. Maximum file size is 2 MB.
                        </p>
                      </div>
                      <button
                        onClick={() => fileInputRef.current?.click()}
                        disabled={loading}
                        className="px-5 py-2.5 bg-white border border-slate-300 rounded-lg text-sm font-medium text-slate-700 hover:bg-slate-50 transition-colors focus:outline-none focus:ring-2 focus:ring-indigo-500 focus:ring-offset-1 shadow-sm disabled:opacity-50"
                      >
                        Browse Files
                      </button>
                    </div>
                  ) : (
                    <div className="flex flex-col items-center space-y-4">
                      <div className="w-14 h-14 bg-white shadow-sm border border-slate-200 rounded-lg flex items-center justify-center">
                        <FileType className="w-7 h-7 text-indigo-600" />
                      </div>
                      <div>
                        <h4 className="text-base font-semibold text-slate-900 truncate max-w-xs sm:max-w-md mx-auto" title={file.name}>
                          {file.name}
                        </h4>
                        <p className="text-sm text-slate-500">
                          {formatFileSize(file.size)}
                        </p>
                      </div>
                      <div className="flex items-center gap-3 pt-2">
                        <button
                          onClick={handleClear}
                          disabled={loading}
                          className="px-4 py-2 bg-white border border-rose-200 text-rose-600 hover:bg-rose-50 rounded-lg text-sm font-medium transition-colors inline-flex items-center gap-2 disabled:opacity-50"
                        >
                          <Trash2 className="w-4 h-4" />
                          Remove
                        </button>
                        <button
                          onClick={handleUpload}
                          disabled={loading}
                          className="px-5 py-2 bg-indigo-600 text-white rounded-lg text-sm font-medium hover:bg-indigo-700 transition-colors inline-flex items-center gap-2 disabled:opacity-50 shadow-sm"
                        >
                          {loading ? (
                            <>
                              <div className="w-4 h-4 border-2 border-white border-t-transparent rounded-full animate-spin" />
                              Uploading...
                            </>
                          ) : (
                            <>
                              <UploadCloud className="w-4 h-4" />
                              Upload Data
                            </>
                          )}
                        </button>
                      </div>
                    </div>
                  )}
                </div>
              </CardContent>
            </Card>
          </div>

          {/* Instructions Sidebar */}
          <div className="md:col-span-1 space-y-4">
            <Card>
              <CardContent className="p-5">
                <h4 className="font-semibold text-slate-900 mb-3 text-sm">Required CSV Format</h4>
                <p className="text-xs text-slate-500 mb-4 leading-relaxed">
                  The uploaded CSV file must contain a header row with strictly matching column names. Data validation is transactional.
                </p>
                <div className="space-y-3">
                  <div>
                    <span className="inline-flex items-center px-2 py-0.5 rounded text-xs font-medium bg-slate-100 text-slate-800 mb-1 border border-slate-200">
                      roll_number
                    </span>
                    <p className="text-xs text-slate-500">Max 100 characters. Existing rolls are safely skipped.</p>
                  </div>
                  <div>
                    <span className="inline-flex items-center px-2 py-0.5 rounded text-xs font-medium bg-slate-100 text-slate-800 mb-1 border border-slate-200">
                      official_name
                    </span>
                    <p className="text-xs text-slate-500">Max 150 characters.</p>
                  </div>
                  <div>
                    <span className="inline-flex items-center px-2 py-0.5 rounded text-xs font-medium bg-slate-100 text-slate-800 mb-1 border border-slate-200">
                      official_cgpa
                    </span>
                    <p className="text-xs text-slate-500">Numeric value between 0.0 and 10.0.</p>
                  </div>
                  <div>
                    <span className="inline-flex items-center px-2 py-0.5 rounded text-xs font-medium bg-slate-100 text-slate-800 mb-1 border border-slate-200">
                      branch
                    </span>
                    <p className="text-xs text-slate-500">Max 100 characters (e.g. 'Computer Science').</p>
                  </div>
                </div>
                
                <div className="mt-5 pt-4 border-t border-slate-100">
                  <h4 className="font-semibold text-slate-900 mb-2 text-sm">Rules</h4>
                  <ul className="text-xs text-slate-500 space-y-2 list-disc pl-4">
                    <li>Maximum file size is 2 MB.</li>
                    <li>Maximum limit is 10,000 rows.</li>
                    <li>If a single row fails validation, the entire upload is aborted.</li>
                  </ul>
                </div>
              </CardContent>
            </Card>
          </div>
        </div>
      )}
    </div>
  );
};

export default TnpCsvUpload;
