import { Link } from "react-router-dom";

export default function Footer() {
  return (
    <footer className="bg-slate-950 py-12 text-sm text-slate-400">
      <div className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8">
        <div className="flex flex-col justify-between gap-8 border-b border-slate-800/80 pb-8 md:flex-row md:items-center">
          <div>
            <div className="flex items-center gap-2">
              <span className="text-base font-bold text-white">
                Interview<span className="text-sky-400">Arena</span>
              </span>
              <span className="rounded border border-slate-800 bg-slate-900 px-2 py-0.5 text-[11px] font-mono text-slate-400">
                v0.2.0
              </span>
            </div>
            <p className="mt-2 max-w-md text-xs leading-relaxed text-slate-400">
              Interactive Mock Interview Simulator built with React, Tailwind
              CSS, FastAPI, PostgreSQL (Supabase), SQLAlchemy, and structured AI
              evaluation.
            </p>
          </div>

          <div className="flex flex-wrap gap-6 text-xs font-medium text-slate-300">
            <a href="#features" className="hover:text-sky-400">
              Features
            </a>
            <a href="#how-it-works" className="hover:text-sky-400">
              How It Works
            </a>
            <a href="#domains" className="hover:text-sky-400">
              Domains
            </a>
            <Link to="/login" className="hover:text-sky-400">
              Sign In
            </Link>
            <Link to="/register" className="hover:text-sky-400">
              Start Interview
            </Link>
          </div>
        </div>

        <div className="mt-6 flex flex-col justify-between gap-2 text-xs text-slate-500 sm:flex-row sm:items-center">
          <p>
            Skill Lab Project • Developed by{" "}
            <span className="text-slate-300">Preethi U D</span> (USN:{" "}
            <span className="font-mono text-slate-300">1TE25CS209</span>, Roll
            No: <span className="font-mono text-slate-300">28</span>)
          </p>
          <p className="font-mono">React • FastAPI • Supabase PostgreSQL</p>
        </div>
      </div>
    </footer>
  );
}
