import { Link, NavLink, useNavigate } from "react-router-dom";
import {
  History,
  LayoutDashboard,
  LogOut,
  PlayCircle,
} from "lucide-react";
import { useAuth } from "../context/AuthContext";
import FireStreakBadge from "./FireStreakBadge";

const NAV_ITEMS = [
  { to: "/dashboard", label: "Dashboard", icon: LayoutDashboard },
  { to: "/interview/new", label: "New Interview", icon: PlayCircle },
  { to: "/history", label: "History", icon: History },
];

export default function AppShell({ children }) {
  const { student, logout } = useAuth();
  const navigate = useNavigate();

  const handleLogout = () => {
    logout();
    navigate("/login", { replace: true });
  };

  return (
    <div className="min-h-screen bg-slate-950 text-slate-100">
      <header className="sticky top-0 z-40 border-b border-slate-800 bg-slate-950/90 backdrop-blur-md">
        <div className="mx-auto flex max-w-7xl flex-wrap items-center justify-between gap-4 px-4 py-3.5 sm:px-6 lg:px-8">
          <div className="flex items-center gap-6">
            <Link to="/" className="text-base font-bold tracking-tight text-white">
              Interview<span className="text-sky-400">Arena</span>
            </Link>

            <nav className="flex items-center gap-1.5">
              {NAV_ITEMS.map((item) => {
                const Icon = item.icon;
                return (
                  <NavLink
                    key={item.to}
                    to={item.to}
                    className={({ isActive }) =>
                      `inline-flex items-center gap-1.5 rounded-lg px-3 py-1.5 text-xs font-medium transition ${
                        isActive
                          ? "bg-sky-500/15 text-sky-300 border border-sky-500/30"
                          : "text-slate-400 hover:bg-slate-900 hover:text-slate-200"
                      }`
                    }
                  >
                    <Icon className="h-3.5 w-3.5" />
                    {item.label}
                  </NavLink>
                );
              })}
            </nav>
          </div>

          <div className="flex items-center gap-3">
            <FireStreakBadge
              streak={student?.current_streak ?? 0}
              longest={student?.longest_streak ?? 0}
            />
            <div className="hidden text-right sm:block">
              <p className="text-xs font-medium text-slate-200">
                {student?.name}
              </p>
              <p className="text-[11px] font-mono text-slate-400">
                {student?.usn} • Roll #{student?.roll_number}
              </p>
            </div>
            <button
              type="button"
              onClick={handleLogout}
              className="inline-flex items-center gap-1.5 rounded-lg border border-slate-800 bg-slate-900 px-3 py-1.5 text-xs font-medium text-slate-300 transition hover:bg-slate-800 hover:text-white"
            >
              <LogOut className="h-3.5 w-3.5" />
              Sign Out
            </button>
          </div>
        </div>
      </header>

      <main className="mx-auto max-w-7xl px-4 py-8 sm:px-6 lg:px-8">
        {children}
      </main>
    </div>
  );
}
