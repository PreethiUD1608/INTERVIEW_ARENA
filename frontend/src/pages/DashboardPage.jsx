import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import {
  Award,
  BarChart3,
  BookOpen,
  CheckCircle2,
  Compass,
  Flame,
  PlayCircle,
  Sparkles,
  User,
} from "lucide-react";
import { getStreakTier } from "../components/FireStreakBadge";
import {
  Bar,
  BarChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import AppShell from "../components/AppShell";
import { fetchDashboard } from "../api/performance";
import { fetchDomains } from "../api/domains";

export default function DashboardPage() {
  const [dashboard, setDashboard] = useState(null);
  const [domains, setDomains] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    let active = true;
    Promise.all([fetchDashboard(), fetchDomains()])
      .then(([dashData, domainList]) => {
        if (!active) return;
        setDashboard(dashData);
        setDomains(domainList);
      })
      .catch((err) => {
        if (!active) return;
        setError(err.message || "Failed to load dashboard data.");
      })
      .finally(() => {
        if (active) setLoading(false);
      });

    return () => {
      active = false;
    };
  }, []);

  if (loading) {
    return (
      <AppShell>
        <div className="flex items-center justify-center py-20">
          <div className="flex items-center gap-3 rounded-lg border border-slate-800 bg-slate-900 px-5 py-3 text-sm font-mono text-slate-300">
            <span className="h-2.5 w-2.5 animate-pulse rounded-full bg-sky-400" />
            Loading student analytics...
          </div>
        </div>
      </AppShell>
    );
  }

  if (error) {
    return (
      <AppShell>
        <div className="rounded-xl border border-red-500/40 bg-red-500/10 p-6 text-sm text-red-300">
          {error}
        </div>
      </AppShell>
    );
  }

  const student = dashboard?.student;
  const domainPerf = dashboard?.domain_performance || [];
  const recentAttempts = dashboard?.recent_attempts || [];
  const recommendations = dashboard?.recommended_topics || [];
  const weeklyStreak = dashboard?.weekly_streak || [];
  const currentStreak = student?.current_streak ?? 0;
  const longestStreak = student?.longest_streak ?? 0;
  const streakTier = getStreakTier(currentStreak);

  return (
    <AppShell>
      <div className="space-y-8">
        {/* Student Profile Banner */}
        <section className="rounded-xl border border-slate-800 bg-slate-900/90 p-6">
          <div className="flex flex-col justify-between gap-5 sm:flex-row sm:items-center">
            <div className="flex items-center gap-4">
              <div className="flex h-12 w-12 items-center justify-center rounded-xl border border-sky-500/30 bg-sky-500/10 text-sky-400">
                <User className="h-6 w-6" />
              </div>
              <div>
                <p className="text-xs font-mono uppercase tracking-wider text-sky-400">
                  Student Dashboard
                </p>
                <h1 className="text-2xl font-bold text-white">
                  {student?.name}
                </h1>
                <p className="mt-0.5 text-xs text-slate-400">
                  {student?.email} • USN:{" "}
                  <span className="font-mono text-slate-200">
                    {student?.usn}
                  </span>{" "}
                  • Roll No:{" "}
                  <span className="font-mono text-slate-200">
                    {student?.roll_number}
                  </span>
                </p>
              </div>
            </div>

            <Link
              to="/interview/new"
              className="inline-flex items-center justify-center gap-2 rounded-lg bg-sky-500 px-5 py-2.5 text-sm font-semibold text-slate-950 transition hover:bg-sky-400"
            >
              <PlayCircle className="h-4 w-4" />
              Start New Interview
            </Link>
          </div>
        </section>

        {/* Daily Fire Streak Banner */}
        <section
          className={`relative overflow-hidden rounded-xl border p-6 ${
            currentStreak > 0
              ? "border-orange-500/40 bg-gradient-to-r from-slate-900 via-orange-950/25 to-slate-900 shadow-[0_0_28px_rgba(249,115,22,0.16)]"
              : "border-slate-800 bg-slate-900/80"
          }`}
        >
          <div className="flex flex-col justify-between gap-6 lg:flex-row lg:items-center">
            <div className="flex items-center gap-4">
              <div
                className={`flex h-14 w-14 shrink-0 items-center justify-center rounded-2xl bg-gradient-to-br ${streakTier.ring} p-0.5 shadow-lg`}
              >
                <div className="flex h-full w-full items-center justify-center rounded-[14px] bg-slate-950">
                  <Flame
                    className={`h-7 w-7 ${
                      currentStreak > 0
                        ? "fill-orange-500 text-amber-300 animate-pulse"
                        : "text-slate-500"
                    }`}
                  />
                </div>
              </div>

              <div>
                <div className="flex items-center gap-2.5">
                  <span className="text-xs font-mono uppercase tracking-wider text-orange-400">
                    Daily Practice Streak
                  </span>
                  <span className="rounded-full border border-orange-500/30 bg-orange-500/15 px-2.5 py-0.5 text-[11px] font-mono font-semibold text-orange-300">
                    {streakTier.label}
                  </span>
                </div>
                <div className="mt-1 flex flex-wrap items-baseline gap-3">
                  <span className="font-mono text-2xl font-bold text-white">
                    {currentStreak} {currentStreak === 1 ? "Day" : "Days"} Active
                  </span>
                  <span className="text-xs font-mono text-slate-400">
                    • Best Streak: {longestStreak}{" "}
                    {longestStreak === 1 ? "Day" : "Days"}
                  </span>
                </div>
                <p className="mt-1 text-xs text-slate-400">
                  {currentStreak > 0
                    ? "Your flame is lit today! Come back daily to keep the streak burning."
                    : "Start an interview today to ignite your daily fire streak."}
                </p>
              </div>
            </div>

            {weeklyStreak.length > 0 && (
              <div className="flex items-center gap-2 sm:gap-3">
                {weeklyStreak.map((day) => (
                  <div
                    key={day.date}
                    className={`flex flex-col items-center gap-1.5 rounded-lg border px-2.5 py-2 text-[11px] font-mono ${
                      day.active
                        ? "border-orange-500/40 bg-orange-500/10 text-orange-200"
                        : "border-slate-800 bg-slate-950/70 text-slate-500"
                    } ${day.is_today ? "ring-1 ring-amber-400/60" : ""}`}
                  >
                    <span>{day.label}</span>
                    <Flame
                      className={`h-4 w-4 ${
                        day.active
                          ? "fill-orange-500 text-amber-300"
                          : "text-slate-700"
                      }`}
                    />
                  </div>
                ))}
              </div>
            )}
          </div>
        </section>

        {/* KPI Cards */}
        <section className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
          <div className="rounded-xl border border-slate-800 bg-slate-900/70 p-5">
            <div className="flex items-center justify-between text-xs text-slate-400">
              <span>Interviews Completed</span>
              <CheckCircle2 className="h-4 w-4 text-emerald-400" />
            </div>
            <p className="mt-2 font-mono text-3xl font-bold text-white">
              {dashboard?.total_interviews_completed ?? 0}
            </p>
            <p className="mt-1 text-xs text-slate-500">
              {dashboard?.total_questions_answered ?? 0} total answers evaluated
            </p>
          </div>

          <div className="rounded-xl border border-slate-800 bg-slate-900/70 p-5">
            <div className="flex items-center justify-between text-xs text-slate-400">
              <span>Average Score</span>
              <BarChart3 className="h-4 w-4 text-sky-400" />
            </div>
            <p className="mt-2 font-mono text-3xl font-bold text-white">
              {dashboard?.average_score ? `${dashboard.average_score}/10` : "—"}
            </p>
            <p className="mt-1 text-xs text-slate-500">
              Across completed mock interviews
            </p>
          </div>

          <div className="rounded-xl border border-slate-800 bg-slate-900/70 p-5">
            <div className="flex items-center justify-between text-xs text-slate-400">
              <span>Strongest Domain</span>
              <Award className="h-4 w-4 text-amber-400" />
            </div>
            <p className="mt-2 truncate text-lg font-semibold text-white">
              {dashboard?.strongest_domain || "Not enough data"}
            </p>
            <p className="mt-1 text-xs text-slate-500">
              Highest average score track
            </p>
          </div>

          <div className="rounded-xl border border-slate-800 bg-slate-900/70 p-5">
            <div className="flex items-center justify-between text-xs text-slate-400">
              <span>Recommended Focus</span>
              <Compass className="h-4 w-4 text-sky-400" />
            </div>
            <p className="mt-2 font-mono text-3xl font-bold text-white">
              {recommendations.length}
            </p>
            <p className="mt-1 text-xs text-slate-500">
              Active personalized roadmap items
            </p>
          </div>
        </section>

        {/* Chart + Recommendations */}
        <section className="grid gap-6 lg:grid-cols-12">
          <div className="rounded-xl border border-slate-800 bg-slate-900/70 p-6 lg:col-span-7">
            <div className="mb-4 flex items-center justify-between">
              <div>
                <h2 className="text-base font-semibold text-white">
                  Domain-Wise Performance
                </h2>
                <p className="text-xs text-slate-400">
                  Average evaluation score out of 10 per technical track
                </p>
              </div>
            </div>

            {domainPerf.length === 0 ? (
              <div className="flex h-64 flex-col items-center justify-center rounded-lg border border-dashed border-slate-800 bg-slate-950/60 p-6 text-center">
                <BarChart3 className="h-8 w-8 text-slate-600" />
                <p className="mt-3 text-sm font-medium text-slate-300">
                  No completed domain scores yet
                </p>
                <p className="mt-1 max-w-sm text-xs text-slate-500">
                  Complete your first mock interview to unlock domain-level score
                  charts and weak topic detection.
                </p>
              </div>
            ) : (
              <div className="h-64 w-full">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart
                    data={domainPerf}
                    margin={{ top: 10, right: 16, left: -16, bottom: 0 }}
                  >
                    <CartesianGrid strokeDasharray="3 3" stroke="#1E293B" />
                    <XAxis
                      dataKey="domain_name"
                      tick={{ fill: "#94A3B8", fontSize: 11 }}
                      axisLine={{ stroke: "#334155" }}
                    />
                    <YAxis
                      domain={[0, 10]}
                      tick={{ fill: "#94A3B8", fontSize: 11 }}
                      axisLine={{ stroke: "#334155" }}
                    />
                    <Tooltip
                      contentStyle={{
                        backgroundColor: "#0F172A",
                        borderColor: "#334155",
                        borderRadius: "8px",
                        color: "#F8FAFC",
                        fontSize: "12px",
                      }}
                    />
                    <Bar
                      dataKey="average_score"
                      name="Avg Score"
                      fill="#38BDF8"
                      radius={[6, 6, 0, 0]}
                    />
                  </BarChart>
                </ResponsiveContainer>
              </div>
            )}
          </div>

          <div className="rounded-xl border border-slate-800 bg-slate-900/70 p-6 lg:col-span-5">
            <div className="mb-4 flex items-center justify-between">
              <div>
                <h2 className="text-base font-semibold text-white">
                  Recommended Topics
                </h2>
                <p className="text-xs text-slate-400">
                  Targeted next steps based on your attempts
                </p>
              </div>
              <Sparkles className="h-4 w-4 text-sky-400" />
            </div>

            {recommendations.length === 0 ? (
              <div className="space-y-3">
                <p className="text-xs text-slate-400">
                  Start with any of these core domains to build your baseline
                  performance profile:
                </p>
                <div className="space-y-2.5">
                  {domains.slice(0, 4).map((domain) => (
                    <Link
                      key={domain.id}
                      to={`/interview/new?domain=${domain.id}`}
                      className="flex items-center justify-between rounded-lg border border-slate-800 bg-slate-950 p-3 text-xs transition hover:border-sky-500/40"
                    >
                      <div>
                        <p className="font-semibold text-slate-200">
                          {domain.name}
                        </p>
                        <p className="mt-0.5 text-slate-500">
                          {(domain.topics || []).slice(0, 3).join(" • ")}
                        </p>
                      </div>
                      <span className="font-mono text-sky-400">Practice →</span>
                    </Link>
                  ))}
                </div>
              </div>
            ) : (
              <div className="space-y-3">
                {recommendations.map((rec) => (
                  <div
                    key={rec.id}
                    className="rounded-lg border border-amber-500/30 bg-amber-500/5 p-3.5 text-xs space-y-2"
                  >
                    <div className="flex items-center justify-between gap-2">
                      <span className="font-semibold text-amber-300">
                        {rec.domain_name} • {rec.weak_topic}
                      </span>
                      <span className="rounded bg-slate-900 px-2 py-0.5 font-mono text-[11px] text-slate-300">
                        {rec.recommended_difficulty}
                      </span>
                    </div>
                    <p className="text-slate-300">{rec.action_plan}</p>
                    <Link
                      to={`/interview/new?domain=${rec.domain_id}&topic=${encodeURIComponent(
                        rec.weak_topic
                      )}&difficulty=${encodeURIComponent(
                        rec.recommended_difficulty
                      )}`}
                      className="inline-block font-mono font-semibold text-sky-400 hover:text-sky-300"
                    >
                      Practice {rec.weak_topic} →
                    </Link>
                  </div>
                ))}
              </div>
            )}
          </div>
        </section>

        {/* Recent Interview Attempts */}
        <section className="rounded-xl border border-slate-800 bg-slate-900/70 p-6">
          <div className="mb-4 flex items-center justify-between">
            <div>
              <h2 className="text-base font-semibold text-white">
                Recent Interview Attempts
              </h2>
              <p className="text-xs text-slate-400">
                Your latest configured and completed sessions
              </p>
            </div>
            <Link
              to="/history"
              className="text-xs font-medium text-sky-400 hover:text-sky-300"
            >
              View full history →
            </Link>
          </div>

          {recentAttempts.length === 0 ? (
            <div className="rounded-lg border border-dashed border-slate-800 bg-slate-950/60 p-8 text-center">
              <BookOpen className="mx-auto h-7 w-7 text-slate-600" />
              <p className="mt-2 text-sm font-medium text-slate-300">
                No interview sessions started yet
              </p>
              <Link
                to="/interview/new"
                className="mt-4 inline-flex items-center gap-1.5 rounded-lg bg-sky-500 px-4 py-2 text-xs font-semibold text-slate-950 transition hover:bg-sky-400"
              >
                <PlayCircle className="h-3.5 w-3.5" />
                Configure Your First Interview
              </Link>
            </div>
          ) : (
            <div className="overflow-x-auto">
              <table className="w-full text-left text-xs">
                <thead>
                  <tr className="border-b border-slate-800 font-mono text-slate-400">
                    <th className="py-2.5 pr-4">Date</th>
                    <th className="py-2.5 pr-4">Domain</th>
                    <th className="py-2.5 pr-4">Topic</th>
                    <th className="py-2.5 pr-4">Mode</th>
                    <th className="py-2.5 pr-4">Difficulty</th>
                    <th className="py-2.5 pr-4">Progress</th>
                    <th className="py-2.5 pr-4">Score</th>
                    <th className="py-2.5 text-right">Action</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-800/70 text-slate-300">
                  {recentAttempts.map((attempt) => (
                    <tr key={attempt.id} className="hover:bg-slate-950/50">
                      <td className="py-3 pr-4 font-mono text-slate-400">
                        {new Date(attempt.started_at).toLocaleDateString()}
                      </td>
                      <td className="py-3 pr-4 font-medium text-white">
                        {attempt.domain_name}
                      </td>
                      <td className="py-3 pr-4">{attempt.topic}</td>
                      <td className="py-3 pr-4 font-mono">{attempt.mode}</td>
                      <td className="py-3 pr-4">{attempt.difficulty}</td>
                      <td className="py-3 pr-4 font-mono">
                        {attempt.answered_count}/{attempt.total_questions}
                      </td>
                      <td className="py-3 pr-4 font-mono text-sky-300">
                        {attempt.overall_score !== null
                          ? `${attempt.overall_score}/10`
                          : attempt.status}
                      </td>
                      <td className="py-3 text-right">
                        <Link
                          to={
                            attempt.status === "completed"
                              ? `/report/${attempt.id}`
                              : `/interview/${attempt.id}`
                          }
                          className="font-medium text-sky-400 hover:text-sky-300"
                        >
                          {attempt.status === "completed"
                            ? "View Report"
                            : "Resume"}
                        </Link>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </section>
      </div>
    </AppShell>
  );
}
