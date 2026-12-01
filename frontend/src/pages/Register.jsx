import React, { useState, useContext } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import { AuthContext } from '../context/AuthContext';
import { Input } from '../components/ui/Input';
import { Button } from '../components/ui/Button';
import { GraduationCap, ShieldCheck, Building2, User } from 'lucide-react';

const Register = () => {
  const [roleType, setRoleType] = useState('student'); // 'student' or 'tnp'
  
  // Student Fields
  const [studentName, setStudentName] = useState('');
  const [rollNumber, setRollNumber] = useState('');
  const [branch, setBranch] = useState('Computer Science');
  const [cgpa, setCgpa] = useState('');

  // TPO Admin Fields
  const [tpoName, setTpoName] = useState('');
  const [employeeId, setEmployeeId] = useState('');
  const [designation, setDesignation] = useState('Head - Training & Placement');
  const [collegeName, setCollegeName] = useState('');
  const [idCardNumber, setIdCardNumber] = useState('');

  // Shared Fields
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState(null);
  const [success, setSuccess] = useState(false);
  const [isSubmitting, setIsSubmitting] = useState(false);
  const { register } = useContext(AuthContext);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError(null);
    setIsSubmitting(true);
    try {
      let payload;
      if (roleType === 'student') {
        payload = {
          role: 'student',
          email,
          password,
          full_name: studentName.trim() || undefined,
          roll_number: rollNumber.trim().toUpperCase() || undefined,
          branch: branch.trim() || undefined,
          cgpa: cgpa ? parseFloat(cgpa) : undefined
        };
      } else {
        payload = {
          role: 'tnp',
          email,
          password,
          full_name: tpoName.trim() || undefined,
          employee_id: employeeId.trim() || undefined,
          designation: designation.trim() || undefined,
          college_name: collegeName.trim() || undefined
        };
      }
      await register(payload);
      setSuccess(true);
    } catch (err) {
      const msg = err.response?.data?.detail || (err.message === 'Network Error' ? 'Backend connection error. Please ensure backend is running.' : 'Registration failed. Please check your inputs.');
      setError(msg);
    } finally {
      setIsSubmitting(false);
    }
  };

  return (
    <div className="min-h-screen py-12 flex items-center justify-center bg-slate-50 px-4">
      <div className="w-full max-w-lg bg-white p-8 rounded-xl shadow-sm border border-slate-200">
        <div className="text-center mb-6">
          <div className="w-12 h-12 bg-indigo-600 rounded-xl flex items-center justify-center mx-auto mb-4">
            <span className="text-white font-bold text-2xl">P</span>
          </div>
          <h2 className="text-2xl font-bold text-slate-900 tracking-tight">Create an Account</h2>
          <p className="text-sm text-slate-500 mt-1">
            Join the Placement Intelligence Platform
          </p>

          {/* Role Switcher Tabs */}
          <div className="mt-5 grid grid-cols-2 gap-2 p-1 bg-slate-100 rounded-lg">
            <button
              type="button"
              onClick={() => { setRoleType('student'); setError(null); }}
              className={`flex items-center justify-center gap-2 py-2 text-sm font-medium rounded-md transition-colors ${
                roleType === 'student'
                  ? 'bg-white text-indigo-600 shadow-sm'
                  : 'text-slate-600 hover:text-slate-900'
              }`}
            >
              <GraduationCap className="w-4 h-4" />
              Student Registration
            </button>
            <button
              type="button"
              onClick={() => { setRoleType('tnp'); setError(null); }}
              className={`flex items-center justify-center gap-2 py-2 text-sm font-medium rounded-md transition-colors ${
                roleType === 'tnp'
                  ? 'bg-white text-indigo-600 shadow-sm'
                  : 'text-slate-600 hover:text-slate-900'
              }`}
            >
              <ShieldCheck className="w-4 h-4" />
              TPO / Admin Registration
            </button>
          </div>
        </div>

        {error && (
          <div className="mb-6 p-4 bg-rose-50 text-rose-700 text-sm font-medium rounded-md border border-rose-100 flex items-start gap-3">
             <div className="mt-0.5">⚠️</div>
             <div>{error}</div>
          </div>
        )}

        {success ? (
          <div className="text-center space-y-4">
            <div className="p-4 bg-emerald-50 text-emerald-800 text-sm rounded-md border border-emerald-200">
              <p className="font-semibold text-emerald-900 mb-1">
                {roleType === 'student' ? 'Student Registration Successful!' : 'T&P Officer Registration Successful!'}
              </p>
              <p>
                {roleType === 'student'
                  ? 'Your profile has been created and submitted to the Training & Placement department for verification.'
                  : 'Your T&P administrator account has been created. You can now sign in to access the T&P Dashboard.'}
              </p>
            </div>
            <Link to="/login">
              <Button className="w-full">Sign In to Your Account</Button>
            </Link>
          </div>
        ) : (
          <form onSubmit={handleSubmit} className="space-y-4">
            {roleType === 'student' ? (
              <>
                <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                  <Input
                    label="Full Name"
                    type="text"
                    required
                    placeholder="e.g. Rahul Sharma"
                    value={studentName}
                    onChange={(e) => setStudentName(e.target.value)}
                  />
                  <Input
                    label="Roll Number / Admission No."
                    type="text"
                    required
                    placeholder="e.g. 21CS042"
                    value={rollNumber}
                    onChange={(e) => setRollNumber(e.target.value)}
                    hint="Must match your college record"
                  />
                </div>

                <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                  <div className="w-full">
                    <label className="block text-sm font-medium text-slate-700 mb-1">
                      Branch / Department
                    </label>
                    <select
                      value={branch}
                      onChange={(e) => setBranch(e.target.value)}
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
                    value={cgpa}
                    onChange={(e) => setCgpa(e.target.value)}
                  />
                </div>
              </>
            ) : (
              <>
                <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                  <Input
                    label="Officer / Faculty Full Name"
                    type="text"
                    required
                    placeholder="e.g. Dr. Rajesh Kumar"
                    value={tpoName}
                    onChange={(e) => setTpoName(e.target.value)}
                  />
                  <Input
                    label="College / Faculty Employee ID"
                    type="text"
                    required
                    placeholder="e.g. GCET-FAC-204"
                    value={employeeId}
                    onChange={(e) => setEmployeeId(e.target.value)}
                    hint="From your official College ID Card"
                  />
                </div>

                <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                  <div className="w-full">
                    <label className="block text-sm font-medium text-slate-700 mb-1">
                      Designation / Role
                    </label>
                    <select
                      value={designation}
                      onChange={(e) => setDesignation(e.target.value)}
                      className="flex w-full rounded-md border border-slate-300 bg-white px-3 py-2 text-sm text-slate-800 focus:outline-none focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500"
                    >
                      <option value="Head - Training & Placement">Head - Training & Placement</option>
                      <option value="Training & Placement Officer (TPO)">Training & Placement Officer (TPO)</option>
                      <option value="Placement Coordinator">Placement Coordinator</option>
                      <option value="Faculty Placement Coordinator">Faculty Placement Coordinator</option>
                      <option value="Dean - Career Services">Dean - Career Services</option>
                    </select>
                  </div>
                  <Input
                    label="College / Institute Name"
                    type="text"
                    required
                    placeholder="e.g. GCET, Greater Noida"
                    value={collegeName}
                    onChange={(e) => setCollegeName(e.target.value)}
                  />
                </div>

                <Input
                  label="College ID Card Number / Reference"
                  type="text"
                  placeholder="e.g. ID-CARD-REF-9921"
                  value={idCardNumber}
                  onChange={(e) => setIdCardNumber(e.target.value)}
                  hint="For institutional authentication & audit log"
                />
              </>
            )}

            <div className="border-t border-slate-100 pt-3 space-y-4">
              <Input
                label={roleType === 'student' ? "Email Address" : "Official College Email Address"}
                type="email"
                required
                placeholder={roleType === 'student' ? "you@college.edu" : "tpo@college.edu"}
                value={email}
                onChange={(e) => setEmail(e.target.value)}
              />
              <Input
                label="Password"
                type="password"
                required
                placeholder="••••••••"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                hint="Must be at least 8 characters."
              />
            </div>

            <div className="bg-indigo-50/70 p-3 rounded-lg border border-indigo-100 text-xs text-indigo-700">
              {roleType === 'student'
                ? "ℹ️ Student records are verified by the T&P department before tests and drive applications."
                : "ℹ️ TPO Administrator accounts have full access to manage job drives, view students, and verify academic profiles."}
            </div>

            <Button
              type="submit"
              isLoading={isSubmitting}
              className="w-full py-2.5 text-base mt-2"
            >
              {roleType === 'student' ? "Register Student Account" : "Register TPO / Admin Account"}
            </Button>
          </form>
        )}
        
        {!success && (
          <p className="mt-6 text-center text-sm text-slate-600">
            Already have an account? <Link to="/login" className="text-indigo-600 font-medium hover:underline focus:outline-none focus:ring-2 focus:ring-indigo-500 rounded-sm">Sign in</Link>
          </p>
        )}
      </div>
    </div>
  );
};

export default Register;
