import React, { useState, useEffect } from 'react';
import { Modal } from './ui/Modal';
import { Button } from './ui/Button';
import { Input } from './ui/Input';
import { Alert } from './ui/Alert';
import { Badge } from './ui/Badge';
import client from '../api/client';
import { CheckCircle2, AlertCircle, ArrowRight, UserCheck, ShieldAlert, RefreshCw } from 'lucide-react';

export const LinkStudentModal = ({ isOpen, onClose, initialRollNumber = '', onSuccess }) => {
  const [rollNumber, setRollNumber] = useState('');
  const [email, setEmail] = useState('');

  // Preview state
  const [previewData, setPreviewData] = useState(null);
  const [previewInputs, setPreviewInputs] = useState(null);
  const [isPreviewLoading, setIsPreviewLoading] = useState(false);
  const [previewError, setPreviewError] = useState(null);

  // Link mutation state
  const [isLinking, setIsLinking] = useState(false);
  const [linkError, setLinkError] = useState(null);
  const [linkSuccess, setLinkSuccess] = useState(null);

  useEffect(() => {
    if (isOpen) {
      setRollNumber(initialRollNumber || '');
      setEmail('');
      setPreviewData(null);
      setPreviewInputs(null);
      setPreviewError(null);
      setLinkError(null);
      setLinkSuccess(null);
      setIsPreviewLoading(false);
      setIsLinking(false);
    }
  }, [isOpen, initialRollNumber]);

  const handleInputChange = (setter) => (e) => {
    setter(e.target.value);
    setLinkError(null);
  };

  const isPreviewStale = !previewData ||
    rollNumber.trim() !== (previewInputs?.rollNumber || '') ||
    email.trim() !== (previewInputs?.email || '');

  const formatErrorMessage = (err, fallback) => {
    if (!err.response) {
      return "Network error. Please check your connection and try again.";
    }
    const status = err.response.status;
    const detail = err.response.data?.detail;
    if (status === 401 || status === 403) {
      return detail || "Unauthorized: T&P Admin privileges required.";
    }
    if (status === 404) {
      return detail || "Record not found: Please verify the roll number and email.";
    }
    if (status === 409) {
      return detail || "Conflict: Roll number or user account is already linked.";
    }
    if (status === 400) {
      return detail || "Invalid request. Please verify the student account role and format.";
    }
    return detail || fallback;
  };

  const handlePreview = async (e) => {
    e?.preventDefault();
    const cleanRoll = rollNumber.trim();
    const cleanEmail = email.trim();

    if (!cleanRoll || !cleanEmail) {
      setPreviewError("Both roll number and account email are required.");
      return;
    }

    setIsPreviewLoading(true);
    setPreviewError(null);
    setLinkError(null);
    setLinkSuccess(null);

    try {
      const res = await client.get(`/tnp/students/${encodeURIComponent(cleanRoll)}/link-preview`, {
        params: { email: cleanEmail }
      });
      setPreviewData(res.data);
      setPreviewInputs({ rollNumber: cleanRoll, email: cleanEmail });
    } catch (err) {
      setPreviewData(null);
      setPreviewInputs(null);
      setPreviewError(formatErrorMessage(err, "Failed to load link preview."));
    } finally {
      setIsPreviewLoading(false);
    }
  };

  const handleConfirmLink = async () => {
    if (isPreviewStale || !previewData) {
      setLinkError("Input details have changed. Please generate a new preview before confirming.");
      return;
    }

    const cleanRoll = previewInputs.rollNumber;
    const cleanEmail = previewInputs.email;

    setIsLinking(true);
    setLinkError(null);

    try {
      const res = await client.post(`/tnp/students/${encodeURIComponent(cleanRoll)}/link-user`, {
        email: cleanEmail
      });
      setLinkSuccess({
        message: res.data?.message || "Student account successfully linked!",
        rollNumber: cleanRoll,
        email: cleanEmail
      });
      onSuccess?.(cleanRoll);
    } catch (err) {
      setLinkError(formatErrorMessage(err, "Failed to complete account linking."));
    } finally {
      setIsLinking(false);
    }
  };

  const handleResetForAnother = () => {
    setRollNumber('');
    setEmail('');
    setPreviewData(null);
    setPreviewInputs(null);
    setPreviewError(null);
    setLinkError(null);
    setLinkSuccess(null);
  };

  return (
    <Modal
      isOpen={isOpen}
      onClose={onClose}
      title="Link Student Account"
      className="max-w-xl"
    >
      <div className="space-y-5">
        {linkSuccess ? (
          <div className="space-y-4 py-2">
            <div className="flex items-center gap-3 p-4 bg-emerald-50 border border-emerald-200 rounded-lg text-emerald-800">
              <CheckCircle2 className="w-6 h-6 text-emerald-600 shrink-0" />
              <div>
                <p className="font-semibold text-emerald-900">{linkSuccess.message}</p>
                <p className="text-sm mt-0.5">
                  Account <span className="font-mono">{linkSuccess.email}</span> is now linked to roll number <span className="font-mono font-medium">{linkSuccess.rollNumber}</span>.
                </p>
              </div>
            </div>

            <div className="flex justify-end gap-3 pt-3">
              <Button variant="secondary" onClick={handleResetForAnother}>
                Link Another Account
              </Button>
              <Button onClick={onClose}>
                Done
              </Button>
            </div>
          </div>
        ) : (
          <>
            <p className="text-sm text-slate-600">
              Associate a registered student user account with an official T&P master-data record. Preview the association to verify details before confirming.
            </p>

            <form onSubmit={handlePreview} className="space-y-4">
              <Input
                label="Official Student Roll Number"
                placeholder="e.g. 23CSD1001"
                value={rollNumber}
                onChange={handleInputChange(setRollNumber)}
                disabled={isPreviewLoading || isLinking}
                required
              />

              <Input
                label="Registered Student Account Email"
                type="email"
                placeholder="student@college.edu"
                value={email}
                onChange={handleInputChange(setEmail)}
                disabled={isPreviewLoading || isLinking}
                required
              />

              <div className="flex justify-between items-center pt-1">
                <span className="text-xs text-slate-500">
                  Step 1: Check master records &amp; account eligibility
                </span>
                <Button
                  type="submit"
                  variant="secondary"
                  size="sm"
                  isLoading={isPreviewLoading}
                  disabled={!rollNumber.trim() || !email.trim() || isLinking}
                >
                  <RefreshCw className="w-3.5 h-3.5 mr-1.5" />
                  Preview Link
                </Button>
              </div>
            </form>

            {previewError && (
              <Alert variant="error">
                {previewError}
              </Alert>
            )}

            {previewData && (
              <div className="space-y-4 pt-2 border-t border-slate-100">
                <div className="bg-slate-50 border border-slate-200 rounded-lg p-4 space-y-3">
                  <div className="flex items-center justify-between pb-2 border-b border-slate-200">
                    <span className="text-xs font-semibold uppercase tracking-wider text-slate-500">
                      Verified Match Preview
                    </span>
                    <Badge variant="primary" className="text-xs">
                      Eligible to Link
                    </Badge>
                  </div>

                  <div className="grid grid-cols-2 gap-3 text-sm">
                    <div>
                      <span className="text-xs text-slate-500 block">Roll Number</span>
                      <span className="font-mono font-medium text-slate-900">{previewData.roll_number}</span>
                    </div>
                    <div>
                      <span className="text-xs text-slate-500 block">Official Name</span>
                      <span className="font-medium text-slate-900">
                        {previewData.official_name || <span className="text-slate-400 italic">Not recorded in master data</span>}
                      </span>
                    </div>
                    <div>
                      <span className="text-xs text-slate-500 block">Registered Email</span>
                      <span className="font-mono text-slate-800 truncate block" title={previewData.email}>
                        {previewData.email}
                      </span>
                    </div>
                    <div>
                      <span className="text-xs text-slate-500 block">User Account ID</span>
                      <span className="font-mono text-slate-800">#{previewData.user_id}</span>
                    </div>
                  </div>
                </div>

                {isPreviewStale && (
                  <div className="text-xs text-amber-700 bg-amber-50 border border-amber-200 rounded p-2.5 flex items-center gap-2">
                    <AlertCircle className="w-4 h-4 shrink-0" />
                    Input fields were modified after preview. Please click &quot;Preview Link&quot; again to refresh.
                  </div>
                )}

                <div className="p-3 bg-indigo-50/50 border border-indigo-100 rounded text-xs text-indigo-900 space-y-1">
                  <p className="font-semibold flex items-center gap-1.5">
                    <ShieldAlert className="w-4 h-4 text-indigo-600" />
                    Confirmation Impact
                  </p>
                  <p>
                    Confirming this action permanently binds user account #{previewData.user_id} to student record {previewData.roll_number}. The student will be authorized to access drives and submit verified resumes under this identity.
                  </p>
                </div>

                {linkError && (
                  <Alert variant="error">
                    {linkError}
                  </Alert>
                )}

                <div className="flex justify-end gap-3 pt-2">
                  <Button
                    variant="secondary"
                    onClick={onClose}
                    disabled={isLinking}
                  >
                    Cancel
                  </Button>
                  <Button
                    onClick={handleConfirmLink}
                    isLoading={isLinking}
                    disabled={isPreviewStale || isPreviewLoading || isLinking}
                  >
                    <UserCheck className="w-4 h-4 mr-1.5" />
                    Confirm &amp; Link Account
                  </Button>
                </div>
              </div>
            )}
          </>
        )}
      </div>
    </Modal>
  );
};
