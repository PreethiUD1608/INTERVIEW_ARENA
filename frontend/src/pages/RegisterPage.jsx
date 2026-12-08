import { useState } from "react";
import { Link, Navigate, useNavigate } from "react-router-dom";
import { ArrowLeft, UserPlus } from "lucide-react";
import { useAuth } from "../context/AuthContext";

const EMAIL_RE = /^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$/;
const USN_RE = /^[A-Za-z0-9]{5,30}$/;

export default function RegisterPage() {
  const { isAuthenticated, register } = useAuth();
  const navigate = useNavigate();

  const [form, setForm] = useState({
    name: "",
    email: "",
    usn: "",
    roll_number: "",
    password: "",
    confirmPassword: "",
  });
  const [error, setError] = useState("");
  const [submitting, setSubmitting] = useState(false);

  if (isAuthenticated) {
    return <Navigate to="/dashboard" replace />;
  }

  const updateField = (key) => (e) => {
    setForm((prev) => ({ ...prev, [key]: e.target.value }));
  };

  const validateForm = () => {
    if (form.name.trim().length < 2) {
      return "Full name must be at least 2 characters.";
    }
    if (!EMAIL_RE.test(form.email.trim())) {
      return "Please enter a valid email address.";
    }
    if (!USN_RE.test(form.usn.trim())) {
      return "USN must be 5 to 30 alphanumeric characters without spaces.";
    }
    if (!form.roll_number.trim()) {
      return "Roll number is required.";
    }
    if (
      form.password.length < 8 ||
      !/[A-Za-z]/.test(form.password) ||
      !/\d/.test(form.password)
    ) {
      return "Password must be at least 8 characters and include a letter and a number.";
    }
    if (form.password !== form.confirmPassword) {
      return "Passwords do not match.";
    }
    return "";
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError("");
    const validationError = validateForm();
    if (validationError) {
      setError(validationError);
      return;
    }

    setSubmitting(true);
    try {
      await register({
        name: form.name.trim(),
        email: form.email.trim(),
        usn: form.usn.trim().toUpperCase(),
        roll_number: form.roll_number.trim(),
        password: form.password,
      });
      navigate("/dashboard", { replace: true });
    } catch (err) {
      setError(err.message || "Registration failed. Please try again.");
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="min-h-screen bg-slate-950 text-slate-100 flex items-center justify-center p-6">
      <div className="w-full max-w-lg space-y-6">
        <Link
          to="/"
          className="inline-flex items-center gap-1.5 text-xs font-mono text-slate-400 transition hover:text-sky-400"
        >
          <ArrowLeft className="h-3.5 w-3.5" />
          Back to InterviewArena
        </Link>

        <div className="rounded-xl border border-slate-800 bg-slate-900 p-8 shadow-xl">
          <div className="mb-6">
            <span className="text-xs font-mono uppercase tracking-wider text-sky-400">
              Student Registration
            </span>
            <h1 className="mt-1 text-2xl font-bold text-white">
              Create your InterviewArena account
            </h1>
            <p className="mt-1.5 text-sm text-slate-400">
              Track interview scores, weak topics, and personalized roadmaps.
            </p>
          </div>

          {error && (
            <div className="mb-5 rounded-lg border border-red-500/40 bg-red-500/10 px-4 py-3 text-xs text-red-300">
              {error}
            </div>
          )}

          <form onSubmit={handleSubmit} className="space-y-4">
            <div>
              <label
                htmlFor="reg-name"
                className="block text-xs font-medium text-slate-300"
              >
                Full Name
              </label>
              <input
                id="reg-name"
                type="text"
                required
                value={form.name}
                onChange={updateField("name")}
                placeholder="Preethi U D"
                className="mt-1.5 w-full rounded-lg border border-slate-700 bg-slate-950 px-3.5 py-2.5 text-sm text-white placeholder-slate-500 focus:border-sky-500 focus:outline-none"
              />
            </div>

            <div>
              <label
                htmlFor="reg-email"
                className="block text-xs font-medium text-slate-300"
              >
                Email Address
              </label>
              <input
                id="reg-email"
                type="email"
                autoComplete="email"
                required
                value={form.email}
                onChange={updateField("email")}
                placeholder="preethi@college.edu"
                className="mt-1.5 w-full rounded-lg border border-slate-700 bg-slate-950 px-3.5 py-2.5 text-sm text-white placeholder-slate-500 focus:border-sky-500 focus:outline-none"
              />
            </div>

            <div className="grid gap-4 sm:grid-cols-2">
              <div>
                <label
                  htmlFor="reg-usn"
                  className="block text-xs font-medium text-slate-300"
                >
                  USN
                </label>
                <input
                  id="reg-usn"
                  type="text"
                  required
                  value={form.usn}
                  onChange={updateField("usn")}
                  placeholder="1TE25CS209"
                  className="mt-1.5 w-full rounded-lg border border-slate-700 bg-slate-950 px-3.5 py-2.5 text-sm font-mono uppercase text-white placeholder-slate-500 focus:border-sky-500 focus:outline-none"
                />
              </div>
              <div>
                <label
                  htmlFor="reg-roll"
                  className="block text-xs font-medium text-slate-300"
                >
                  Roll Number
                </label>
                <input
                  id="reg-roll"
                  type="text"
                  required
                  value={form.roll_number}
                  onChange={updateField("roll_number")}
                  placeholder="28"
                  className="mt-1.5 w-full rounded-lg border border-slate-700 bg-slate-950 px-3.5 py-2.5 text-sm font-mono text-white placeholder-slate-500 focus:border-sky-500 focus:outline-none"
                />
              </div>
            </div>

            <div className="grid gap-4 sm:grid-cols-2">
              <div>
                <label
                  htmlFor="reg-password"
                  className="block text-xs font-medium text-slate-300"
                >
                  Password
                </label>
                <input
                  id="reg-password"
                  type="password"
                  autoComplete="new-password"
                  required
                  value={form.password}
                  onChange={updateField("password")}
                  placeholder="Min 8 chars (letters + digits)"
                  className="mt-1.5 w-full rounded-lg border border-slate-700 bg-slate-950 px-3.5 py-2.5 text-sm text-white placeholder-slate-500 focus:border-sky-500 focus:outline-none"
                />
              </div>
              <div>
                <label
                  htmlFor="reg-confirm"
                  className="block text-xs font-medium text-slate-300"
                >
                  Confirm Password
                </label>
                <input
                  id="reg-confirm"
                  type="password"
                  autoComplete="new-password"
                  required
                  value={form.confirmPassword}
                  onChange={updateField("confirmPassword")}
                  placeholder="Re-enter password"
                  className="mt-1.5 w-full rounded-lg border border-slate-700 bg-slate-950 px-3.5 py-2.5 text-sm text-white placeholder-slate-500 focus:border-sky-500 focus:outline-none"
                />
              </div>
            </div>

            <button
              type="submit"
              disabled={submitting}
              className="inline-flex w-full items-center justify-center gap-2 rounded-lg bg-sky-500 px-4 py-2.5 text-sm font-semibold text-slate-950 transition hover:bg-sky-400 disabled:cursor-not-allowed disabled:opacity-60"
            >
              <UserPlus className="h-4 w-4" />
              {submitting ? "Creating account..." : "Create Account"}
            </button>
          </form>

          <p className="mt-6 text-center text-xs text-slate-400">
            Already registered?{" "}
            <Link
              to="/login"
              className="font-semibold text-sky-400 hover:text-sky-300"
            >
              Sign in here
            </Link>
          </p>
        </div>
      </div>
    </div>
  );
}
