import React, { useState, useEffect, useRef } from 'react';
import client from '../api/client';
import { PageHeader } from '../components/ui/PageHeader';
import { Card, CardContent, CardHeader, CardTitle, CardFooter } from '../components/ui/Card';
import { Button } from '../components/ui/Button';
import { Badge } from '../components/ui/Badge';
import { LoadingState } from '../components/ui/LoadingState';
import { ErrorState, EmptyState } from '../components/ui/States';
import { Alert } from '../components/ui/Alert';
import { Modal } from '../components/ui/Modal';
import { Brain, Clock, ChevronRight, ChevronLeft, CheckCircle2, AlertCircle, FileText, Send } from 'lucide-react';

const CATEGORIES = [
  "General Aptitude",
  "Software Engineering",
  "Core CS Concepts",
  "TCS Pattern",
  "Infosys Pattern",
  "Product Company Pattern"
];

const StudentTests = () => {
  // Navigation state: 'selection' | 'generating' | 'taking' | 'submitting' | 'result'
  const [step, setStep] = useState('selection');
  // History state
  const [historyData, setHistoryData] = useState(null);
  const [historyLoading, setHistoryLoading] = useState(false);
  const [historyError, setHistoryError] = useState(null);

  
  // Test Session Data
  const [sessionData, setSessionData] = useState(null);
  const [answers, setAnswers] = useState({});
  const [currentQuestionIndex, setCurrentQuestionIndex] = useState(0);
  const [timeRemaining, setTimeRemaining] = useState(null);
  const [isExpired, setIsExpired] = useState(false);
  
  // Error / Result Data
  const [error, setError] = useState(null);
  const [result, setResult] = useState(null);
  const [isSubmitModalOpen, setIsSubmitModalOpen] = useState(false);
  
  const timerRef = useRef(null);

  // Clean up timer on unmount
  useEffect(() => {
    return () => {
      if (timerRef.current) clearInterval(timerRef.current);
    };
  }, []);

  const startTimer = (expiresAtString) => {
    if (timerRef.current) clearInterval(timerRef.current);
    
    const expiryTime = new Date(expiresAtString).getTime();
    
    timerRef.current = setInterval(() => {
      const now = new Date().getTime();
      const distance = expiryTime - now;
      
      if (distance <= 0) {
        clearInterval(timerRef.current);
        setTimeRemaining(0);
        setIsExpired(true);
      } else {
        setTimeRemaining(distance);
      }
    }, 1000);
  };

  
  const fetchHistory = async () => {
    setHistoryLoading(true);
    setHistoryError(null);
    try {
      const res = await client.get('/tests/history');
      setHistoryData(res.data);
    } catch (err) {
      setHistoryError(err.response?.data?.detail || "Failed to fetch test history.");
    } finally {
      setHistoryLoading(false);
    }
  };

  useEffect(() => {
    if (step === 'selection') {
      fetchHistory();
    }
  }, [step]);

  const handleStartTest = async (category) => {
    try {
      setStep('generating');
      setError(null);
      // Backend limit default is 5, max 20. Let's use 10.
      const res = await client.get(`/tests/generate/${encodeURIComponent(category)}?limit=10`);
      
      setSessionData(res.data);
      setAnswers({});
      setCurrentQuestionIndex(0);
      setIsExpired(false);
      
      startTimer(res.data.expires_at);
      setStep('taking');
    } catch (err) {
      setError(err.response?.data?.detail || "Failed to generate test. Please try again.");
      setStep('selection');
    }
  };

  const handleSelectOption = (questionId, option) => {
    if (isExpired) return;
    setAnswers(prev => ({
      ...prev,
      [questionId]: option
    }));
  };

  const handleSubmitConfirm = () => {
    setIsSubmitModalOpen(true);
  };

  const executeSubmit = async () => {
    if (!sessionData?.session_id) return;
    
    try {
      setStep('submitting');
      setError(null);
      setIsSubmitModalOpen(false);
      
      if (timerRef.current) clearInterval(timerRef.current);
      
      const payload = {
        session_id: sessionData.session_id,
        answers: answers
      };
      
      const res = await client.post('/tests/submit', payload);
      setResult(res.data);
      setStep('result');
    } catch (err) {
      setError(err.response?.data?.detail || "Failed to submit test.");
      setStep('taking');
    }
  };

  const handleBackToSelection = () => {
    setStep('selection');
    setSessionData(null);
    setAnswers({});
    setResult(null);
    setError(null);
    setIsExpired(false);
    if (timerRef.current) clearInterval(timerRef.current);
  };

  const formatTime = (ms) => {
    if (ms <= 0) return "00:00";
    const totalSeconds = Math.floor(ms / 1000);
    const m = Math.floor(totalSeconds / 60);
    const s = totalSeconds % 60;
    return `${m.toString().padStart(2, '0')}:${s.toString().padStart(2, '0')}`;
  };

  
  const renderHistory = () => {
    if (historyLoading) return <LoadingState message="Loading your past assessments..." />;
    if (historyError) return <ErrorState title="History Error" message={historyError} onRetry={fetchHistory} />;
    
    if (!historyData || historyData.total_attempts === 0) {
      return (
        <EmptyState 
          title="No previous assessments"
          description="You haven't taken any mock tests yet. Select a category above to start practicing."
        />
      );
    }

    return (
      <div className="space-y-6 mt-12">
        <div className="flex items-center gap-3 border-b border-slate-200 pb-2">
          <h3 className="text-lg font-bold text-slate-900">Assessment History</h3>
          {Number.isFinite(historyData?.total_attempts) && historyData.total_attempts >= 0 && (
            <Badge variant="secondary">{historyData.total_attempts} Total Attempts</Badge>
          )}
        </div>
        
        {/* Best Scores Summary */}
        <div className="flex flex-wrap gap-3">
          {Object.entries(historyData.best_score_by_category || {}).map(([cat, score]) => (
            <div key={cat} className="flex items-center gap-2 px-4 py-2 bg-slate-50 border border-slate-200 rounded-lg">
              <span className="text-sm font-medium text-slate-600">{cat}:</span>
              <span className="text-sm font-bold text-indigo-700">{Number(score).toFixed(1)}%</span>
            </div>
          ))}
        </div>

        {/* History Table */}
        <div className="bg-white border border-slate-200 rounded-xl shadow-sm overflow-hidden">
          <div className="overflow-x-auto">
            <table className="min-w-full divide-y divide-slate-200">
              <thead className="bg-slate-50">
                <tr>
                  <th className="px-6 py-3 text-left text-xs font-medium text-slate-500 uppercase tracking-wider">Category</th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-slate-500 uppercase tracking-wider">Score</th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-slate-500 uppercase tracking-wider">Date Taken</th>
                </tr>
              </thead>
              <tbody className="bg-white divide-y divide-slate-100">
                {historyData.history.map((record, idx) => (
                  <tr key={idx} className="hover:bg-slate-50 transition-colors">
                    <td className="px-6 py-4 whitespace-nowrap text-sm font-medium text-slate-900">
                      {record.category}
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-sm font-semibold text-slate-700">
                      <Badge variant={record.score_percentage >= 70 ? 'success' : record.score_percentage >= 40 ? 'warning' : 'error'}>
                        {Number(record.score_percentage).toFixed(1)}%
                      </Badge>
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-sm text-slate-500">
                      {record.taken_at ? new Date(record.taken_at).toLocaleDateString(undefined, {
                        year: 'numeric',
                        month: 'short',
                        day: 'numeric',
                        hour: '2-digit',
                        minute: '2-digit'
                      }) : 'Unknown Date'}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      </div>
    );
  };

  const renderSelection = () => (
    <div className="space-y-6">
      <PageHeader 
        title="Assessments" 
        description="Take mock technical assessments to prepare for campus placements." 
      />
      {error && (
        <Alert variant="error" className="mb-4">
          <div className="flex gap-2">
            <AlertCircle className="w-5 h-5 shrink-0" />
            <span>{error}</span>
          </div>
        </Alert>
      )}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
        {CATEGORIES.map((cat, idx) => (
          <Card key={idx} className="flex flex-col h-full hover:border-indigo-200 transition-colors">
            <CardHeader className="pb-3">
              <CardTitle className="flex items-center gap-2">
                <Brain className="w-5 h-5 text-indigo-600" />
                {cat}
              </CardTitle>
            </CardHeader>
            <CardContent className="flex-1 text-sm text-slate-600">
              Practice 10 multiple-choice questions focusing on core concepts and patterns commonly seen in this category.
            </CardContent>
            <CardFooter className="pt-0">
              <Button onClick={() => handleStartTest(cat)} className="w-full">
                Start Test
              </Button>
            </CardFooter>
          </Card>
        ))}
      </div>
        {renderHistory()}
    </div>
  );

  const renderGenerating = () => (
    <div className="py-20 flex justify-center">
      <LoadingState message="Generating AI-powered assessment... This may take a moment if creating new questions." />
    </div>
  );

  const renderTaking = () => {
    if (!sessionData || !sessionData.questions.length) return null;
    
    const currentQuestion = sessionData.questions[currentQuestionIndex];
    const totalQuestions = sessionData.questions.length;
    const answeredCount = Object.keys(answers).length;
    
    return (
      <div className="space-y-6 max-w-4xl mx-auto">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 bg-white p-4 rounded-lg border border-slate-200 shadow-sm">
          <div>
            <h2 className="font-bold text-slate-900">{sessionData.category} Assessment</h2>
            <p className="text-sm text-slate-500">Question {currentQuestionIndex + 1} of {totalQuestions}</p>
          </div>
          <div className="flex items-center gap-4">
            <div className="text-sm font-medium text-slate-600">
              Answered: {answeredCount}/{totalQuestions}
            </div>
            <div className={`flex items-center gap-2 px-3 py-1.5 rounded-full font-mono text-sm font-bold border ${isExpired ? 'bg-rose-50 text-rose-700 border-rose-200' : timeRemaining && timeRemaining < 300000 ? 'bg-amber-50 text-amber-700 border-amber-200' : 'bg-slate-100 text-slate-700 border-slate-200'}`}>
              <Clock className="w-4 h-4" />
              {timeRemaining !== null ? formatTime(timeRemaining) : '--:--'}
            </div>
          </div>
        </div>

        {error && (
          <Alert variant="error">
            <div className="flex gap-2">
              <AlertCircle className="w-5 h-5 shrink-0" />
              <span>{error}</span>
            </div>
          </Alert>
        )}

        {isExpired && (
          <Alert variant="warning" className="bg-amber-50 text-amber-900 border-amber-200">
            <div className="flex gap-2 font-medium">
              <AlertCircle className="w-5 h-5 shrink-0" />
              <span>Session expired. The server will reject further answers. Please submit what you have or return to assessments.</span>
            </div>
          </Alert>
        )}

        <Card className="border-t-4 border-t-indigo-600 shadow-md">
          <CardHeader className="pb-4 border-b border-slate-100 bg-slate-50/50">
            <p className="text-lg font-medium text-slate-800 whitespace-pre-wrap leading-relaxed">
              {currentQuestion.question_text}
            </p>
          </CardHeader>
          <CardContent className="pt-6">
            <div className="space-y-3">
              {[
                { key: 'A', text: currentQuestion.option_a },
                { key: 'B', text: currentQuestion.option_b },
                { key: 'C', text: currentQuestion.option_c },
                { key: 'D', text: currentQuestion.option_d }
              ].map((opt) => {
                const isSelected = answers[currentQuestion.id] === opt.key;
                return (
                  <button
                    key={opt.key}
                    onClick={() => handleSelectOption(currentQuestion.id, opt.key)}
                    disabled={isExpired}
                    className={`w-full text-left p-4 rounded-lg border-2 transition-all flex items-start gap-3
                      ${isSelected 
                        ? 'border-indigo-600 bg-indigo-50/50 text-indigo-900' 
                        : 'border-slate-200 bg-white hover:border-indigo-300 hover:bg-slate-50 text-slate-700'
                      }
                      ${isExpired ? 'opacity-70 cursor-not-allowed' : 'cursor-pointer'}
                    `}
                  >
                    <div className={`w-6 h-6 shrink-0 flex items-center justify-center rounded-full text-xs font-bold border
                      ${isSelected ? 'bg-indigo-600 border-indigo-600 text-white' : 'bg-slate-100 border-slate-300 text-slate-500'}
                    `}>
                      {opt.key}
                    </div>
                    <span className="mt-0.5 leading-snug">{opt.text}</span>
                  </button>
                );
              })}
            </div>
          </CardContent>
          <CardFooter className="bg-slate-50 py-4 border-t border-slate-100 flex justify-between">
            <Button 
              variant="outline" 
              onClick={() => setCurrentQuestionIndex(prev => Math.max(0, prev - 1))}
              disabled={currentQuestionIndex === 0}
              className="flex items-center gap-1"
            >
              <ChevronLeft className="w-4 h-4" /> Previous
            </Button>
            
            <div className="flex gap-3">
              {currentQuestionIndex < totalQuestions - 1 ? (
                <Button 
                  onClick={() => setCurrentQuestionIndex(prev => Math.min(totalQuestions - 1, prev + 1))}
                  className="flex items-center gap-1"
                >
                  Next <ChevronRight className="w-4 h-4" />
                </Button>
              ) : (
                <Button 
                  onClick={handleSubmitConfirm}
                  variant="success"
                  className="flex items-center gap-2"
                >
                  <Send className="w-4 h-4" /> Submit Test
                </Button>
              )}
            </div>
          </CardFooter>
        </Card>

        {/* Progress Bar (Visual) */}
        <div className="w-full bg-slate-200 h-2 rounded-full overflow-hidden">
          <div 
            className="bg-indigo-600 h-full transition-all duration-300 ease-out"
            style={{ width: `${((currentQuestionIndex + 1) / totalQuestions) * 100}%` }}
          />
        </div>

        <Modal
          isOpen={isSubmitModalOpen}
          onClose={() => setIsSubmitModalOpen(false)}
          title="Submit Assessment"
        >
          <div className="space-y-4">
            <p className="text-sm text-slate-600">
              Are you sure you want to submit? You have answered {answeredCount} out of {totalQuestions} questions.
            </p>
            <div className="flex justify-end gap-3 pt-4 border-t border-slate-100">
              <Button variant="secondary" onClick={() => setIsSubmitModalOpen(false)}>
                Cancel
              </Button>
              <Button onClick={executeSubmit} variant="success">
                Confirm Submit
              </Button>
            </div>
          </div>
        </Modal>
      </div>
    );
  };

  const renderSubmitting = () => (
    <div className="py-20 flex justify-center">
      <LoadingState message="Submitting answers and calculating score..." />
    </div>
  );

  const renderResult = () => {
    if (!result) return null;
    
    return (
      <div className="max-w-2xl mx-auto space-y-6">
        <Card className="text-center overflow-hidden border-0 shadow-lg">
          <div className="bg-indigo-600 py-8 px-6 text-white flex flex-col items-center">
            <CheckCircle2 className="w-16 h-16 mb-4 text-emerald-300" />
            <h2 className="text-2xl font-bold mb-1">Assessment Complete</h2>
            <p className="text-indigo-100">{result.message}</p>
          </div>
          
          <CardContent className="pt-8 pb-10 px-6">
            <div className="mb-8">
              <p className="text-sm font-semibold text-slate-500 uppercase tracking-wider mb-2">
                {result.category} Score
              </p>
              <div className="flex items-baseline justify-center gap-1 text-slate-900">
                <span className="text-6xl font-black tracking-tight">{result.score_percentage.toFixed(0)}</span>
                <span className="text-2xl font-bold text-slate-400">%</span>
              </div>
            </div>
            
            <Button onClick={handleBackToSelection} size="lg" className="w-full sm:w-auto min-w-[200px]">
              Back to Assessments
            </Button>
          </CardContent>
        </Card>
      </div>
    );
  };

  return (
    <div className="pb-8">
      {step === 'selection' && renderSelection()}
      {step === 'generating' && renderGenerating()}
      {step === 'taking' && renderTaking()}
      {step === 'submitting' && renderSubmitting()}
      {step === 'result' && renderResult()}
    </div>
  );
};

export default StudentTests;
