import {
  Activity,
  BarChart3,
  Clock,
  Compass,
  History,
  Lightbulb,
  Target,
} from "lucide-react";

const FEATURES = [
  {
    icon: Activity,
    title: "Adaptive Interview Engine",
    badge: "Dynamic Difficulty",
    description:
      "Adjusts your next question automatically based on your evaluation score—scaling up on strong answers (8–10) or reinforcing fundamentals (0–4).",
  },
  {
    icon: Clock,
    title: "Interview Pressure Mode",
    badge: "Timed Simulation",
    description:
      "Simulate real screening rounds with configurable countdown timers and auto-submission tracking to build composure under time constraints.",
  },
  {
    icon: Lightbulb,
    title: "Smart Hint System",
    badge: "Progressive Guidance",
    description:
      "Stuck on a concept? Unlock progressive, layered hints that nudge your reasoning forward without immediately giving away the solution.",
  },
  {
    icon: Target,
    title: "Weak Topic Detection",
    badge: "Concept Diagnostics",
    description:
      "Tracks topic-level performance across attempts to surface recurring conceptual gaps and missing technical keywords.",
  },
  {
    icon: Compass,
    title: "Personalized Learning Roadmap",
    badge: "Targeted Next Steps",
    description:
      "Converts weak areas into a structured study plan—recommending foundational topics before advancing to harder interview rounds.",
  },
  {
    icon: BarChart3,
    title: "Performance Analytics",
    badge: "Score Breakdown",
    description:
      "Inspect correctness, completeness, strengths, weaknesses, and improvement trends over time with interactive Recharts visualizations.",
  },
  {
    icon: History,
    title: "Interview History & Replay",
    badge: "Attempt Archive",
    description:
      "Revisit past sessions anytime to compare scores across attempts and review both your original answers and suggested improvements.",
  },
];

export default function FeaturesSection() {
  return (
    <section
      id="features"
      className="border-b border-slate-800/80 bg-slate-950 py-16 sm:py-20"
    >
      <div className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8">
        <div className="max-w-2xl">
          <p className="text-xs font-mono uppercase tracking-wider text-sky-400">
            Platform Capabilities
          </p>
          <h2 className="mt-2 text-3xl font-bold tracking-tight text-white sm:text-4xl">
            Built for measurable interview readiness
          </h2>
          <p className="mt-3 text-slate-400">
            Every feature targets a specific stage of technical preparation—from
            timed problem-solving to post-interview gap analysis.
          </p>
        </div>

        <div className="mt-10 grid gap-5 sm:grid-cols-2 lg:grid-cols-3">
          {FEATURES.map((feature) => {
            const Icon = feature.icon;
            return (
              <div
                key={feature.title}
                className="group rounded-xl border border-slate-800 bg-slate-900/70 p-6 transition hover:border-sky-500/40 hover:bg-slate-900"
              >
                <div className="flex items-center justify-between">
                  <div className="flex h-10 w-10 items-center justify-center rounded-lg border border-slate-700 bg-slate-950 text-sky-400 transition group-hover:border-sky-500/40">
                    <Icon className="h-5 w-5" />
                  </div>
                  <span className="rounded-full border border-slate-800 bg-slate-950 px-2.5 py-0.5 text-[11px] font-mono text-slate-400">
                    {feature.badge}
                  </span>
                </div>
                <h3 className="mt-4 text-lg font-semibold text-white">
                  {feature.title}
                </h3>
                <p className="mt-2 text-sm leading-relaxed text-slate-400">
                  {feature.description}
                </p>
              </div>
            );
          })}
        </div>
      </div>
    </section>
  );
}
