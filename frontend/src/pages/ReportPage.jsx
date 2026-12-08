import { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";
import {
  AlertTriangle,
  ArrowLeft,
  Award,
  CheckCircle2,
  Compass,
  PlayCircle,
} from "lucide-react";
import {
  Bar,
  BarChart,
  CartesianGrid,
  Legend,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import AppShell from "../components/AppShell";
import { fetchPerformanceReport } from "../api/performance";

export default function ReportPage() {
  const { sessionId } = useParams();
  const [report, setReport] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    let active = true;
    setLoading(true);
    fetchPerformanceReport(sessionId)
      .then((data) => {
        if (active) setReport(data);
      })
      .catch((err) => {
        if (active) setError(err.message || "Failed to load interview report.");
      })
      .finally(() => {
        if (active) setLoading(false);
      });

    return () => {
      active = false;
    };
  }, [sessionId]);

  if (loading) {
    return (
      <AppShell>
        <div className="py-20 text-center text-sm font-mono text-slate-400">
          Generating Performance Report...
        </div>
      </AppShell>
    );
  }

  if (error || !report) {
    return (
      <AppShell>
        <div className="rounded-xl border border-red-500/40 bg-red-500/10 p-6 text-sm text-red-300 space-y-3">
          <p>{error || "Report unavailable."}</p>
          <Link to="/dashboard" className="text-xs font-semibold text-sky-400">
            ← Back to Dashboard
          </Link>
        </div>
      </AppShell>
    );
  }

  const { session, question_results: results, recommended_next_session: nextRec } =
    report;

  const chartData = results.map((item) => ({
    name: `Q${item.question_order}`,
    Score: item.score,
    Correctness: item.correctness,
    Completeness: item.completeness,
  }));

  const nextPracticeUrl = `/interview/new?domain=${nextRec.domain_id}&topic=${encodeURIComponent(
    nextRec.topic || "All Topics"
  )}&difficulty=${encodeURIComponent(nextRec.difficulty || "Beginner")}`;

  return (
    <AppShell>
      <div className="space-y-8">
        <div className="flex flex-wrap items-center justify-between gap-4">
          <div>
            <Link
              to="/dashboard"
              className="inline-flex items-center gap-1.5 text-xs font-mono text-slate-400 hover:text-sky-400"
            >
              <ArrowLeft className="h-3.5 w-3.5" />
              Back to Dashboard
            </Link>
            <h1 className="mt-1 text-2xl font-bold text-white">
              Performance Report — {session.domain_name}
            </h1>
            <p className="mt-1 text-xs font-mono text-slate-400">
              Session #{session.id} • {session.mode} Mode • Starting Difficulty:{" "}
              {session.difficulty}
            </p>
          </div>

          <Link
            to={nextPracticeUrl}
            className="inline-flex items-center gap-2 rounded-lg bg-sky-500 px-4 py-2.5 text-sm font-semibold text-slate-950 transition hover:bg-sky-400"
          >
            <PlayCircle className="h-4 w-4" />
            Practice Recommended Next
          </Link>
        </div>

        {/* Summary KPIs */}
        <section className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
          <div className="rounded-xl border border-slate-800 bg-slate-900/70 p-5">
            <p className="text-xs text-slate-400">Overall Score</p>
            <p className="mt-2 font-mono text-3xl font-bold text-sky-400">
              {report.overall_score}/10
            </p>
            <p className="mt-1 text-xs text-slate-500">
              {report.answered_count} of {session.total_questions} answered
            </p>
          </div>

          <div className="rounded-xl border border-slate-800 bg-slate-900/70 p-5">
            <p className="text-xs text-slate-400">Avg Correctness</p>
            <p className="mt-2 font-mono text-3xl font-bold text-emerald-400">
              {report.average_correctness}/10
            </p>
            <p className="mt-1 text-xs text-slate-500">
              Conceptual & keyword accuracy
            </p>
          </div>

          <div className="rounded-xl border border-slate-800 bg-slate-900/70 p-5">
            <p className="text-xs text-slate-400">Avg Completeness</p>
            <p className="mt-2 font-mono text-3xl font-bold text-amber-300">
              {report.average_completeness}/10
            </p>
            <p className="mt-1 text-xs text-slate-500">
              Coverage of expected components
            </p>
          </div>

          <div className="rounded-xl border border-slate-800 bg-slate-900/70 p-5">
            <p className="text-xs text-slate-400">Domain Average</p>
            <p className="mt-2 font-mono text-3xl font-bold text-white">
              {report.domain_average_score}/10
            </p>
            <p className="mt-1 text-xs text-slate-500">
              Your average in {session.domain_name}
            </p>
          </div>
        </section>

        {/* Chart + Topics & Roadmap */}
        <section className="grid gap-6 lg:grid-cols-12">
          <div className="rounded-xl border border-slate-800 bg-slate-900/70 p-6 lg:col-span-7">
            <h2 className="text-base font-semibold text-white">
              Question-Wise Score Breakdown
            </h2>
            <p className="text-xs text-slate-400">
              Comparing overall score, correctness, and completeness across
              questions
            </p>

            {chartData.length === 0 ? (
              <div className="mt-4 rounded-lg border border-dashed border-slate-800 p-8 text-center text-xs text-slate-500">
                No answered questions recorded in this session.
              </div>
            ) : (
              <div className="mt-4 h-64 w-full">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={chartData}>
                    <CartesianGrid strokeDasharray="3 3" stroke="#1E293B" />
                    <XAxis
                      dataKey="name"
                      tick={{ fill: "#94A3B8", fontSize: 11 }}
                    />
                    <YAxis
                      domain={[0, 10]}
                      tick={{ fill: "#94A3B8", fontSize: 11 }}
                    />
                    <Tooltip
                      contentStyle={{
                        backgroundColor: "#0F172A",
                        borderColor: "#334155",
                        borderRadius: "8px",
                        fontSize: "12px",
                      }}
                    />
                    <Legend wrapperStyle={{ fontSize: "12px" }} />
                    <Bar dataKey="Score" fill="#38BDF8" radius={[4, 4, 0, 0]} />
                    <Bar
                      dataKey="Correctness"
                      fill="#10B981"
                      radius={[4, 4, 0, 0]}
                    />
                    <Bar
                      dataKey="Completeness"
                      fill="#F59E0B"
                      radius={[4, 4, 0, 0]}
                    />
                  </BarChart>
                </ResponsiveContainer>
              </div>
            )}
          </div>

          <div className="space-y-5 lg:col-span-5">
            <div className="rounded-xl border border-slate-800 bg-slate-900/70 p-6 space-y-4">
              <div className="flex items-center gap-2 text-sm font-semibold text-white">
                <Award className="h-4 w-4 text-sky-400" />
                Topic Diagnostics
              </div>

              <div>
                <p className="text-xs font-medium text-emerald-400">
                  Strong Topics
                </p>
                <div className="mt-1.5 flex flex-wrap gap-1.5">
                  {report.strong_topics.length > 0 ? (
                    report.strong_topics.map((t) => (
                      <span
                        key={t}
                        className="inline-flex items-center gap-1 rounded-md border border-emerald-500/30 bg-emerald-500/10 px-2.5 py-1 text-xs text-emerald-300"
                      >
                        <CheckCircle2 className="h-3 w-3" />
                        {t}
                      </span>
                    ))
                  ) : (
                    <span className="text-xs text-slate-500">
                      Keep practicing to establish strong topics (7.5+).
                    </span>
                  )}
                </div>
              </div>

              <div>
                <p className="text-xs font-medium text-amber-300">
                  Weak Topics
                </p>
                <div className="mt-1.5 flex flex-wrap gap-1.5">
                  {report.weak_topics.length > 0 ? (
                    report.weak_topics.map((t) => (
                      <span
                        key={t}
                        className="inline-flex items-center gap-1 rounded-md border border-amber-500/30 bg-amber-500/10 px-2.5 py-1 text-xs text-amber-200"
                      >
                        <AlertTriangle className="h-3 w-3" />
                        {t}
                      </span>
                    ))
                  ) : (
                    <span className="text-xs text-slate-500">
                      No weak topics flagged in this session.
                    </span>
                  )}
                </div>
              </div>
            </div>

            <div className="rounded-xl border border-slate-800 bg-slate-900/70 p-6 space-y-3">
              <div className="flex items-center gap-2 text-sm font-semibold text-white">
                <Compass className="h-4 w-4 text-sky-400" />
                Improvement Plan & Next Session
              </div>
              <ul className="list-disc space-y-1.5 pl-4 text-xs text-slate-300">
                {report.improvement_suggestions.map((tip, idx) => (
                  <li key={idx}>{tip}</li>
                ))}
              </ul>
              <div className="rounded-lg border border-sky-500/30 bg-sky-500/10 p-3 text-xs text-sky-200">
                <span className="font-semibold">Recommended Next:</span>{" "}
                {nextRec.domain_name} • {nextRec.topic} ({nextRec.difficulty},{" "}
                {nextRec.mode}) — {nextRec.reason}
              </div>
            </div>
          </div>
        </section>

        {/* Detailed Question-by-Question Review */}
        <section className="space-y-4">
          <h2 className="text-lg font-semibold text-white">
            Question-by-Question Review
          </h2>

          {results.map((item) => (
            <div
              key={item.question_id}
              className="rounded-xl border border-slate-800 bg-slate-900/70 p-6 space-y-4 text-xs"
            >
              <div className="flex flex-wrap items-center justify-between gap-2">
                <div className="flex items-center gap-2 font-mono">
                  <span className="rounded bg-slate-800 px-2 py-0.5 text-slate-200">
                    Q{item.question_order}
                  </span>
                  <span className="text-sky-400">{item.topic}</span>
                  <span className="text-slate-500">• {item.difficulty}</span>
                </div>
                <div className="flex items-center gap-3 font-mono">
                  <span className="text-slate-400">
                    Hints: {item.hints_used}
                  </span>
                  <span className="rounded bg-sky-500/15 px-2.5 py-0.5 font-semibold text-sky-300">
                    Score: {item.score}/10
                  </span>
                </div>
              </div>

              <p className="whitespace-pre-line text-sm font-medium text-white">
                {item.question_text}
              </p>

              <div className="grid gap-4 md:grid-cols-2">
                <div className="rounded-lg border border-slate-800 bg-slate-950 p-4">
                  <p className="font-mono text-[11px] uppercase text-slate-400">
                    Your Submission
                  </p>
                  <pre className="mt-1.5 overflow-x-auto whitespace-pre-wrap font-mono text-[11px] leading-relaxed text-slate-300">
                    {item.answer_text || "(No answer text recorded)"}
                  </pre>
                </div>
                <div className="rounded-lg border border-slate-800 bg-slate-950 p-4">
                  <p className="font-mono text-[11px] uppercase text-sky-400">
                    Suggested Improved Solution
                  </p>
                  <pre className="mt-1.5 overflow-x-auto whitespace-pre-wrap font-mono text-[11px] leading-relaxed text-slate-300">
                    {item.suggested_answer}
                  </pre>
                </div>
              </div>

              <div className="grid gap-4 sm:grid-cols-2">
                <div>
                  <p className="font-semibold text-emerald-400">Strengths</p>
                  <ul className="mt-1 list-disc space-y-1 pl-4 text-slate-300">
                    {item.strengths.map((s, idx) => (
                      <li key={idx}>{s}</li>
                    ))}
                  </ul>
                </div>
                <div>
                  <p className="font-semibold text-amber-300">
                    Weaknesses & Missing Concepts
                  </p>
                  <ul className="mt-1 list-disc space-y-1 pl-4 text-slate-300">
                    {item.weaknesses.map((w, idx) => (
                      <li key={idx}>{w}</li>
                    ))}
                  </ul>
                </div>
              </div>
            </div>
          ))}
        </section>
      </div>
    </AppShell>
  );
}
