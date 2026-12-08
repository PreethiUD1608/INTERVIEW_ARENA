import { useEffect, useMemo, useState } from "react";
import { useNavigate, useSearchParams } from "react-router-dom";
import {
  Activity,
  Clock,
  Layers,
  PlayCircle,
  SlidersHorizontal,
} from "lucide-react";
import AppShell from "../components/AppShell";
import { fetchDomains } from "../api/domains";
import { startInterview } from "../api/interviews";

const DIFFICULTIES = ["Beginner", "Intermediate", "Advanced"];
const QUESTION_COUNTS = [3, 5, 8, 10];
const DURATIONS = [5, 10, 15, 20, 30];
const CODING_LANGUAGES = ["Python", "C++", "Java", "JavaScript", "C"];
const MODES = [
  {
    value: "Practice",
    label: "Practice Mode",
    description: "Relaxed pace with optional progressive hints and immediate feedback.",
  },
  {
    value: "Timed",
    label: "Timed Pressure Mode",
    description: "Enforces a strict countdown timer to simulate real interview pressure.",
  },
  {
    value: "Adaptive",
    label: "Adaptive Engine Mode",
    description: "Adjusts next question difficulty dynamically based on your score.",
  },
];

export default function InterviewConfigPage() {
  const navigate = useNavigate();
  const [searchParams] = useSearchParams();
  const preselectedDomainId = Number(searchParams.get("domain")) || null;
  const preselectedTopic = searchParams.get("topic") || "All Topics";
  const preselectedDifficulty = searchParams.get("difficulty") || "Beginner";

  const [domains, setDomains] = useState([]);
  const [domainId, setDomainId] = useState(null);
  const [topic, setTopic] = useState(preselectedTopic);
  const [difficulty, setDifficulty] = useState(
    DIFFICULTIES.includes(preselectedDifficulty)
      ? preselectedDifficulty
      : "Beginner"
  );
  const [totalQuestions, setTotalQuestions] = useState(5);
  const [durationMinutes, setDurationMinutes] = useState(15);
  const [mode, setMode] = useState("Adaptive");
  const [preferredLanguage, setPreferredLanguage] = useState("Python");

  const [loading, setLoading] = useState(true);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    let active = true;
    fetchDomains()
      .then((list) => {
        if (!active) return;
        setDomains(list);
        if (list.length > 0) {
          const match = list.find((d) => d.id === preselectedDomainId);
          setDomainId(match ? match.id : list[0].id);
        }
      })
      .catch((err) => {
        if (!active) return;
        setError(err.message || "Unable to load technical domains.");
      })
      .finally(() => {
        if (active) setLoading(false);
      });

    return () => {
      active = false;
    };
  }, [preselectedDomainId]);

  const selectedDomain = useMemo(
    () => domains.find((d) => d.id === domainId) || null,
    [domains, domainId]
  );

  const handleDomainSelect = (id) => {
    setDomainId(id);
    setTopic("All Topics");
  };

  const handleStart = async (e) => {
    e.preventDefault();
    if (!domainId) {
      setError("Please select a technical domain.");
      return;
    }

    setError("");
    setSubmitting(true);
    try {
      const started = await startInterview({
        domain_id: domainId,
        topic,
        difficulty,
        total_questions: totalQuestions,
        duration_minutes: durationMinutes,
        mode,
      });
      navigate(`/interview/${started.session.id}`, {
        state: {
          initialSessionData: started,
          preferredLanguage:
            selectedDomain?.slug === "dsa" ? preferredLanguage : null,
        },
      });
    } catch (err) {
      setError(err.message || "Failed to start interview session.");
    } finally {
      setSubmitting(false);
    }
  };

  if (loading) {
    return (
      <AppShell>
        <div className="flex items-center justify-center py-20">
          <div className="flex items-center gap-3 rounded-lg border border-slate-800 bg-slate-900 px-5 py-3 text-sm font-mono text-slate-300">
            <span className="h-2.5 w-2.5 animate-pulse rounded-full bg-sky-400" />
            Loading interview configuration...
          </div>
        </div>
      </AppShell>
    );
  }

  return (
    <AppShell>
      <form onSubmit={handleStart} className="space-y-6">
        <div>
          <p className="text-xs font-mono uppercase tracking-wider text-sky-400">
            Interview Setup
          </p>
          <h1 className="mt-1 text-2xl font-bold text-white">
            Configure Mock Interview Session
          </h1>
          <p className="mt-1 text-sm text-slate-400">
            Choose your domain, topic focus, difficulty level, question count,
            duration, and evaluation mode.
          </p>
        </div>

        {error && (
          <div className="rounded-lg border border-red-500/40 bg-red-500/10 px-4 py-3 text-xs text-red-300">
            {error}
          </div>
        )}

        <div className="grid gap-6 lg:grid-cols-12">
          <div className="space-y-6 lg:col-span-8">
            {/* Domain Picker */}
            <section className="rounded-xl border border-slate-800 bg-slate-900/70 p-6">
              <div className="mb-4 flex items-center gap-2 text-sm font-semibold text-white">
                <Layers className="h-4 w-4 text-sky-400" />
                1. Technical Domain
              </div>
              <div className="grid gap-3 sm:grid-cols-2">
                {domains.map((domain) => {
                  const selected = domain.id === domainId;
                  return (
                    <button
                      key={domain.id}
                      type="button"
                      onClick={() => handleDomainSelect(domain.id)}
                      className={`rounded-xl border p-4 text-left transition ${
                        selected
                          ? "border-sky-500 bg-sky-500/10"
                          : "border-slate-800 bg-slate-950 hover:border-slate-700"
                      }`}
                    >
                      <div className="flex items-center justify-between gap-2">
                        <span className="text-sm font-semibold text-white">
                          {domain.name}
                        </span>
                        <span className="rounded bg-slate-900 px-2 py-0.5 font-mono text-[11px] text-slate-400">
                          {domain.question_count} Qs
                        </span>
                      </div>
                      <p className="mt-1.5 text-xs text-slate-400 line-clamp-2">
                        {domain.description}
                      </p>
                    </button>
                  );
                })}
              </div>
            </section>

            {/* Topic & Difficulty */}
            <section className="rounded-xl border border-slate-800 bg-slate-900/70 p-6 space-y-5">
              <div className="flex items-center gap-2 text-sm font-semibold text-white">
                <SlidersHorizontal className="h-4 w-4 text-sky-400" />
                2. Topic & Starting Difficulty
              </div>

              <div>
                <label className="block text-xs font-medium text-slate-300">
                  Specific Topic
                </label>
                <div className="mt-2 flex flex-wrap gap-2">
                  {["All Topics", ...(selectedDomain?.topics || [])].map(
                    (item) => (
                      <button
                        key={item}
                        type="button"
                        onClick={() => setTopic(item)}
                        className={`rounded-lg border px-3 py-1.5 text-xs font-medium transition ${
                          topic === item
                            ? "border-sky-500 bg-sky-500/15 text-sky-300"
                            : "border-slate-800 bg-slate-950 text-slate-400 hover:border-slate-700 hover:text-slate-200"
                        }`}
                      >
                        {item}
                      </button>
                    )
                  )}
                </div>
              </div>

              <div>
                <label className="block text-xs font-medium text-slate-300">
                  Difficulty Level
                </label>
                <div className="mt-2 grid grid-cols-3 gap-3">
                  {DIFFICULTIES.map((level) => (
                    <button
                      key={level}
                      type="button"
                      onClick={() => setDifficulty(level)}
                      className={`rounded-lg border py-2.5 text-xs font-semibold transition ${
                        difficulty === level
                          ? "border-sky-500 bg-sky-500/15 text-sky-300"
                          : "border-slate-800 bg-slate-950 text-slate-400 hover:border-slate-700 hover:text-slate-200"
                      }`}
                    >
                      {level}
                    </button>
                  ))}
                </div>
              </div>

              {selectedDomain?.slug === "dsa" && (
                <div>
                  <label className="block text-xs font-medium text-slate-300">
                    Coding Language (DSA Practice)
                  </label>
                  <div className="mt-2 flex flex-wrap gap-2">
                    {CODING_LANGUAGES.map((lang) => (
                      <button
                        key={lang}
                        type="button"
                        onClick={() => setPreferredLanguage(lang)}
                        className={`rounded-lg border px-3.5 py-2 font-mono text-xs font-semibold transition ${
                          preferredLanguage === lang
                            ? "border-sky-500 bg-sky-500/15 text-sky-300"
                            : "border-slate-800 bg-slate-950 text-slate-400 hover:border-slate-700 hover:text-slate-200"
                        }`}
                      >
                        {lang}
                      </button>
                    ))}
                  </div>
                </div>
              )}
            </section>

            {/* Mode, Questions & Duration */}
            <section className="rounded-xl border border-slate-800 bg-slate-900/70 p-6 space-y-5">
              <div className="flex items-center gap-2 text-sm font-semibold text-white">
                <Activity className="h-4 w-4 text-sky-400" />
                3. Interview Mode & Timing
              </div>

              <div className="grid gap-3 sm:grid-cols-3">
                {MODES.map((m) => {
                  const selected = mode === m.value;
                  return (
                    <button
                      key={m.value}
                      type="button"
                      onClick={() => setMode(m.value)}
                      className={`rounded-xl border p-4 text-left transition ${
                        selected
                          ? "border-sky-500 bg-sky-500/10"
                          : "border-slate-800 bg-slate-950 hover:border-slate-700"
                      }`}
                    >
                      <p className="text-xs font-semibold text-white">
                        {m.label}
                      </p>
                      <p className="mt-1.5 text-[11px] leading-relaxed text-slate-400">
                        {m.description}
                      </p>
                    </button>
                  );
                })}
              </div>

              <div className="grid gap-5 sm:grid-cols-2">
                <div>
                  <label className="block text-xs font-medium text-slate-300">
                    Number of Questions
                  </label>
                  <div className="mt-2 flex gap-2">
                    {QUESTION_COUNTS.map((count) => (
                      <button
                        key={count}
                        type="button"
                        onClick={() => setTotalQuestions(count)}
                        className={`flex-1 rounded-lg border py-2 font-mono text-xs font-semibold transition ${
                          totalQuestions === count
                            ? "border-sky-500 bg-sky-500/15 text-sky-300"
                            : "border-slate-800 bg-slate-950 text-slate-400 hover:border-slate-700"
                        }`}
                      >
                        {count}
                      </button>
                    ))}
                  </div>
                </div>

                <div>
                  <label className="flex items-center gap-1.5 text-xs font-medium text-slate-300">
                    <Clock className="h-3.5 w-3.5 text-slate-400" />
                    Duration (Minutes)
                  </label>
                  <div className="mt-2 flex gap-2">
                    {DURATIONS.map((mins) => (
                      <button
                        key={mins}
                        type="button"
                        onClick={() => setDurationMinutes(mins)}
                        className={`flex-1 rounded-lg border py-2 font-mono text-xs font-semibold transition ${
                          durationMinutes === mins
                            ? "border-sky-500 bg-sky-500/15 text-sky-300"
                            : "border-slate-800 bg-slate-950 text-slate-400 hover:border-slate-700"
                        }`}
                      >
                        {mins}m
                      </button>
                    ))}
                  </div>
                </div>
              </div>
            </section>
          </div>

          {/* Summary Sidebar */}
          <aside className="lg:col-span-4">
            <div className="sticky top-24 rounded-xl border border-slate-800 bg-slate-900 p-6 space-y-5">
              <div>
                <span className="text-xs font-mono uppercase tracking-wider text-sky-400">
                  Session Blueprint
                </span>
                <h2 className="mt-1 text-lg font-semibold text-white">
                  Ready to Launch
                </h2>
              </div>

              <dl className="space-y-3 border-y border-slate-800 py-4 text-xs">
                <div className="flex justify-between gap-2">
                  <dt className="text-slate-400">Domain</dt>
                  <dd className="text-right font-medium text-white">
                    {selectedDomain?.name || "—"}
                  </dd>
                </div>
                <div className="flex justify-between gap-2">
                  <dt className="text-slate-400">Topic Focus</dt>
                  <dd className="text-right font-medium text-slate-200">
                    {topic}
                  </dd>
                </div>
                <div className="flex justify-between gap-2">
                  <dt className="text-slate-400">Difficulty</dt>
                  <dd className="font-mono text-sky-300">{difficulty}</dd>
                </div>
                <div className="flex justify-between gap-2">
                  <dt className="text-slate-400">Mode</dt>
                  <dd className="font-mono text-slate-200">{mode}</dd>
                </div>
                {selectedDomain?.slug === "dsa" && (
                  <div className="flex justify-between gap-2">
                    <dt className="text-slate-400">Code Language</dt>
                    <dd className="font-mono text-emerald-300">
                      {preferredLanguage}
                    </dd>
                  </div>
                )}
                <div className="flex justify-between gap-2">
                  <dt className="text-slate-400">Questions</dt>
                  <dd className="font-mono text-slate-200">{totalQuestions}</dd>
                </div>
                <div className="flex justify-between gap-2">
                  <dt className="text-slate-400">Time Limit</dt>
                  <dd className="font-mono text-slate-200">
                    {mode === "Practice"
                      ? `${durationMinutes}m (Flexible)`
                      : `${durationMinutes}m Countdown`}
                  </dd>
                </div>
              </dl>

              <button
                type="submit"
                disabled={submitting || !domainId}
                className="inline-flex w-full items-center justify-center gap-2 rounded-lg bg-sky-500 px-4 py-3 text-sm font-semibold text-slate-950 transition hover:bg-sky-400 disabled:cursor-not-allowed disabled:opacity-60"
              >
                <PlayCircle className="h-4 w-4" />
                {submitting ? "Starting Session..." : "Start Interview"}
              </button>
            </div>
          </aside>
        </div>
      </form>
    </AppShell>
  );
}
