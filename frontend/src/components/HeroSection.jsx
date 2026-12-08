import { useState } from "react";
import { Link } from "react-router-dom";
import {
  ArrowRight,
  Clock,
  Lightbulb,
  SlidersHorizontal,
  CheckCircle2,
  Terminal,
} from "lucide-react";

const SAMPLE_SCENARIOS = [
  {
    id: "dsa",
    label: "DSA",
    difficulty: "Intermediate → Advanced",
    timer: "14:28",
    question:
      "Explain how a Hash Map handles collisions and compare chaining vs. open addressing under high load factors.",
    hint: "Consider memory locality, cache performance, and what happens to lookup time when load factor α approaches 1.",
    rubric: [
      { label: "Correctness", score: "8.5 / 10", width: "85%" },
      { label: "Completeness", score: "8.0 / 10", width: "80%" },
      { label: "Complexity Analysis", score: "9.0 / 10", width: "90%" },
    ],
  },
  {
    id: "sql",
    label: "PostgreSQL",
    difficulty: "Beginner → Intermediate",
    timer: "09:45",
    question:
      "What is the difference between a B-Tree index and a sequential scan, and when does PostgreSQL ignore an index?",
    hint: "Think about table cardinality, selectivity, and functions applied directly on indexed columns.",
    rubric: [
      { label: "Correctness", score: "9.0 / 10", width: "90%" },
      { label: "Completeness", score: "7.5 / 10", width: "75%" },
      { label: "Query Planner Insight", score: "8.5 / 10", width: "85%" },
    ],
  },
  {
    id: "backend",
    label: "FastAPI / Backend",
    difficulty: "Intermediate",
    timer: "11:10",
    question:
      "How does JWT stateless authentication work, and why should password hashes use bcrypt instead of SHA-256?",
    hint: "Compare key-stretching cost factors and per-password salts against fast cryptographic digests.",
    rubric: [
      { label: "Correctness", score: "9.2 / 10", width: "92%" },
      { label: "Security Depth", score: "8.8 / 10", width: "88%" },
      { label: "Completeness", score: "8.4 / 10", width: "84%" },
    ],
  },
];

export default function HeroSection() {
  const [selectedId, setSelectedId] = useState("dsa");
  const [showHint, setShowHint] = useState(false);

  const scenario =
    SAMPLE_SCENARIOS.find((item) => item.id === selectedId) ||
    SAMPLE_SCENARIOS[0];

  return (
    <section className="relative overflow-hidden border-b border-slate-800/80 bg-slate-950">
      <div
        className="pointer-events-none absolute inset-0 opacity-20"
        style={{
          backgroundImage:
            "radial-gradient(circle at 1px 1px, rgb(51 65 85) 1px, transparent 0)",
          backgroundSize: "28px 28px",
        }}
      />

      <div className="relative mx-auto grid max-w-7xl gap-12 px-4 py-16 sm:px-6 lg:grid-cols-12 lg:items-center lg:px-8 lg:py-24">
        <div className="lg:col-span-6 space-y-6">
          <div className="inline-flex items-center gap-2 rounded-full border border-sky-500/30 bg-sky-500/10 px-3 py-1 text-xs font-mono text-sky-300">
            <Terminal className="h-3.5 w-3.5" />
            Adaptive Technical Interview Simulator
          </div>

          <h1 className="text-4xl font-bold tracking-tight text-white sm:text-5xl lg:leading-[1.12]">
            Practice technical interviews like an{" "}
            <span className="text-sky-400">engineering workspace</span>, not a
            flashcard quiz.
          </h1>

          <p className="max-w-xl text-base leading-relaxed text-slate-300 sm:text-lg">
            InterviewArena generates domain-specific technical questions,
            evaluates your responses with rule-based and AI-backed criteria,
            adapts question difficulty in real time, and builds a targeted
            roadmap for your weak topics.
          </p>

          <div className="flex flex-wrap items-center gap-4 pt-2">
            <Link
              to="/register"
              className="inline-flex items-center gap-2 rounded-lg bg-sky-500 px-6 py-3 text-sm font-semibold text-slate-950 shadow-sm transition hover:bg-sky-400"
            >
              Start Interview
              <ArrowRight className="h-4 w-4" />
            </Link>
            <a
              href="#domains"
              className="inline-flex items-center gap-2 rounded-lg border border-slate-700 bg-slate-900 px-5 py-3 text-sm font-semibold text-slate-200 transition hover:border-slate-600 hover:bg-slate-800"
            >
              Explore Domains
            </a>
          </div>

          <div className="grid grid-cols-3 gap-4 border-t border-slate-800/80 pt-6 text-sm">
            <div>
              <p className="font-mono text-lg font-semibold text-white">6+</p>
              <p className="text-xs text-slate-400">Core CS & Dev Domains</p>
            </div>
            <div>
              <p className="font-mono text-lg font-semibold text-white">
                3 Modes
              </p>
              <p className="text-xs text-slate-400">
                Practice, Timed & Adaptive
              </p>
            </div>
            <div>
              <p className="font-mono text-lg font-semibold text-white">
                Dual Eval
              </p>
              <p className="text-xs text-slate-400">
                Rule Engine + LLM Feedback
              </p>
            </div>
          </div>
        </div>

        <div className="lg:col-span-6">
          <div className="rounded-xl border border-slate-800 bg-slate-900/95 shadow-2xl">
            <div className="flex flex-wrap items-center justify-between gap-2 border-b border-slate-800 px-4 py-3">
              <div className="flex items-center gap-1.5">
                {SAMPLE_SCENARIOS.map((item) => (
                  <button
                    key={item.id}
                    type="button"
                    onClick={() => {
                      setSelectedId(item.id);
                      setShowHint(false);
                    }}
                    className={`rounded-md px-2.5 py-1 text-xs font-mono transition ${
                      selectedId === item.id
                        ? "bg-sky-500/20 text-sky-300 border border-sky-500/40"
                        : "text-slate-400 hover:bg-slate-800 hover:text-slate-200"
                    }`}
                  >
                    {item.label}
                  </button>
                ))}
              </div>
              <div className="flex items-center gap-3 text-xs font-mono">
                <span className="inline-flex items-center gap-1 text-amber-300">
                  <Clock className="h-3.5 w-3.5" />
                  {scenario.timer}
                </span>
                <span className="inline-flex items-center gap-1 rounded bg-slate-800 px-2 py-0.5 text-slate-300">
                  <SlidersHorizontal className="h-3 w-3 text-sky-400" />
                  {scenario.difficulty}
                </span>
              </div>
            </div>

            <div className="space-y-4 p-5">
              <div>
                <p className="text-xs font-mono uppercase tracking-wider text-slate-400">
                  Question 02 / 05 • Interactive Preview
                </p>
                <p className="mt-1.5 text-sm font-medium leading-relaxed text-slate-100">
                  {scenario.question}
                </p>
              </div>

              <div className="rounded-lg border border-slate-800 bg-slate-950 p-3.5">
                <div className="mb-2 flex items-center justify-between text-xs text-slate-400">
                  <span className="font-mono">student_response.md</span>
                  <button
                    type="button"
                    onClick={() => setShowHint((prev) => !prev)}
                    className="inline-flex items-center gap-1 rounded border border-amber-500/30 bg-amber-500/10 px-2 py-0.5 font-mono text-amber-300 transition hover:bg-amber-500/20"
                  >
                    <Lightbulb className="h-3 w-3" />
                    {showHint ? "Hide Hint" : "Use Smart Hint"}
                  </button>
                </div>
                <p className="font-mono text-xs leading-relaxed text-slate-300">
                  Chaining stores colliding keys in linked buckets per slot,
                  keeping deletions simple. Open addressing probes empty slots
                  in-place for better cache locality, though clustering degrades
                  performance as load factor rises...
                </p>
                {showHint && (
                  <div className="mt-3 rounded border border-amber-500/30 bg-amber-500/10 p-2.5 text-xs text-amber-200">
                    <span className="font-semibold">Hint 1:</span>{" "}
                    {scenario.hint}
                  </div>
                )}
              </div>

              <div className="space-y-2.5 rounded-lg border border-slate-800 bg-slate-950/70 p-3.5">
                <div className="flex items-center justify-between text-xs">
                  <span className="inline-flex items-center gap-1.5 font-semibold text-emerald-400">
                    <CheckCircle2 className="h-3.5 w-3.5" />
                    Structured Evaluation Preview
                  </span>
                  <span className="font-mono text-slate-400">
                    Adaptive Action: Level Up
                  </span>
                </div>
                {scenario.rubric.map((metric) => (
                  <div key={metric.label} className="space-y-1">
                    <div className="flex justify-between text-xs">
                      <span className="text-slate-300">{metric.label}</span>
                      <span className="font-mono text-sky-300">
                        {metric.score}
                      </span>
                    </div>
                    <div className="h-1.5 w-full overflow-hidden rounded-full bg-slate-800">
                      <div
                        className="h-full rounded-full bg-sky-400 transition-all duration-300"
                        style={{ width: metric.width }}
                      />
                    </div>
                  </div>
                ))}
              </div>
            </div>
          </div>
        </div>
      </div>
    </section>
  );
}
