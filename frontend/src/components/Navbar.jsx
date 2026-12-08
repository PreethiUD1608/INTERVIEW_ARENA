import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { Menu, X, ArrowRight, LayoutDashboard, LogOut } from "lucide-react";
import { fetchHealth } from "../api/client";
import { useAuth } from "../context/AuthContext";
import FireStreakBadge from "./FireStreakBadge";

export default function Navbar() {
  const [menuOpen, setMenuOpen] = useState(false);
  const [apiStatus, setApiStatus] = useState("checking");
  const { isAuthenticated, student, logout } = useAuth();

  useEffect(() => {
    let active = true;
    fetchHealth()
      .then((data) => {
        if (!active) return;
        setApiStatus(data?.status === "ok" ? "online" : "degraded");
      })
      .catch(() => {
        if (!active) return;
        setApiStatus("offline");
      });
    return () => {
      active = false;
    };
  }, []);

  const statusMeta = {
    checking: { dot: "bg-amber-400", label: "API Checking" },
    online: { dot: "bg-emerald-400", label: "API Online" },
    degraded: { dot: "bg-amber-400", label: "API Ready (DB Pending)" },
    offline: { dot: "bg-slate-500", label: "API Offline" },
  }[apiStatus];

  return (
    <header className="sticky top-0 z-50 border-b border-slate-800/80 bg-slate-950/90 backdrop-blur-md">
      <div className="mx-auto flex max-w-7xl items-center justify-between px-4 py-3.5 sm:px-6 lg:px-8">
        <Link to="/" className="flex items-center gap-2.5 group">
          <div className="flex h-9 w-9 items-center justify-center rounded-lg border border-sky-500/30 bg-sky-500/10 text-sky-400 transition group-hover:border-sky-400/60">
            <svg
              viewBox="0 0 24 24"
              fill="none"
              className="h-5 w-5"
              stroke="currentColor"
              strokeWidth="2"
              strokeLinecap="round"
              strokeLinejoin="round"
            >
              <path d="M8 9l-3 3 3 3" />
              <path d="M16 9l3 3-3 3" />
              <path d="M13 7l-2 10" />
            </svg>
          </div>
          <div className="leading-tight">
            <span className="text-base font-bold tracking-tight text-slate-100">
              Interview<span className="text-sky-400">Arena</span>
            </span>
            <span className="block text-[11px] font-mono text-slate-400">
              Mock Interview Simulator
            </span>
          </div>
        </Link>

        <nav className="hidden items-center gap-7 text-sm font-medium text-slate-300 md:flex">
          <a href="#features" className="transition hover:text-sky-400">
            Features
          </a>
          <a href="#how-it-works" className="transition hover:text-sky-400">
            How It Works
          </a>
          <a href="#domains" className="transition hover:text-sky-400">
            Domains
          </a>
          <span
            className="inline-flex items-center gap-1.5 rounded-full border border-slate-800 bg-slate-900 px-2.5 py-1 text-xs font-mono text-slate-300"
            title="Live FastAPI backend connectivity status"
          >
            <span className={`h-2 w-2 rounded-full ${statusMeta.dot}`} />
            {statusMeta.label}
          </span>
        </nav>

        <div className="hidden items-center gap-3 md:flex">
          {isAuthenticated ? (
            <>
              <FireStreakBadge
                streak={student?.current_streak ?? 0}
                longest={student?.longest_streak ?? 0}
              />
              <Link
                to="/dashboard"
                className="inline-flex items-center gap-1.5 rounded-lg bg-sky-500 px-4 py-2 text-sm font-semibold text-slate-950 transition hover:bg-sky-400"
              >
                <LayoutDashboard className="h-4 w-4" />
                {student?.name?.split(" ")[0] || "Dashboard"}
              </Link>
              <button
                type="button"
                onClick={logout}
                className="inline-flex items-center gap-1.5 rounded-lg border border-slate-800 px-3 py-2 text-sm font-medium text-slate-300 transition hover:bg-slate-900 hover:text-white"
              >
                <LogOut className="h-4 w-4" />
                Sign Out
              </button>
            </>
          ) : (
            <>
              <Link
                to="/login"
                className="rounded-lg px-3.5 py-2 text-sm font-medium text-slate-300 transition hover:bg-slate-900 hover:text-white"
              >
                Sign In
              </Link>
              <Link
                to="/register"
                className="inline-flex items-center gap-1.5 rounded-lg bg-sky-500 px-4 py-2 text-sm font-semibold text-slate-950 transition hover:bg-sky-400"
              >
                Start Interview
                <ArrowRight className="h-4 w-4" />
              </Link>
            </>
          )}
        </div>

        <button
          type="button"
          aria-label="Toggle navigation menu"
          onClick={() => setMenuOpen((prev) => !prev)}
          className="rounded-lg border border-slate-800 p-2 text-slate-300 hover:bg-slate-900 md:hidden"
        >
          {menuOpen ? <X className="h-5 w-5" /> : <Menu className="h-5 w-5" />}
        </button>
      </div>

      {menuOpen && (
        <div className="border-t border-slate-800 bg-slate-950 px-4 py-4 md:hidden">
          <div className="flex flex-col gap-3 text-sm text-slate-300">
            <a
              href="#features"
              onClick={() => setMenuOpen(false)}
              className="rounded-md px-2 py-1.5 hover:bg-slate-900"
            >
              Features
            </a>
            <a
              href="#how-it-works"
              onClick={() => setMenuOpen(false)}
              className="rounded-md px-2 py-1.5 hover:bg-slate-900"
            >
              How It Works
            </a>
            <a
              href="#domains"
              onClick={() => setMenuOpen(false)}
              className="rounded-md px-2 py-1.5 hover:bg-slate-900"
            >
              Domains
            </a>
            <div className="flex items-center gap-2 px-2 py-1 text-xs font-mono text-slate-400">
              <span className={`h-2 w-2 rounded-full ${statusMeta.dot}`} />
              {statusMeta.label}
            </div>
            <div className="mt-2 flex flex-col gap-2 border-t border-slate-800 pt-3">
              {isAuthenticated ? (
                <>
                  <Link
                    to="/dashboard"
                    onClick={() => setMenuOpen(false)}
                    className="rounded-lg bg-sky-500 px-4 py-2 text-center font-semibold text-slate-950 hover:bg-sky-400"
                  >
                    Go to Dashboard
                  </Link>
                  <button
                    type="button"
                    onClick={() => {
                      logout();
                      setMenuOpen(false);
                    }}
                    className="rounded-lg border border-slate-800 px-4 py-2 text-center font-medium text-slate-200 hover:bg-slate-900"
                  >
                    Sign Out
                  </button>
                </>
              ) : (
                <>
                  <Link
                    to="/login"
                    onClick={() => setMenuOpen(false)}
                    className="rounded-lg border border-slate-800 px-4 py-2 text-center font-medium text-slate-200 hover:bg-slate-900"
                  >
                    Sign In
                  </Link>
                  <Link
                    to="/register"
                    onClick={() => setMenuOpen(false)}
                    className="rounded-lg bg-sky-500 px-4 py-2 text-center font-semibold text-slate-950 hover:bg-sky-400"
                  >
                    Start Interview
                  </Link>
                </>
              )}
            </div>
          </div>
        </div>
      )}
    </header>
  );
}
