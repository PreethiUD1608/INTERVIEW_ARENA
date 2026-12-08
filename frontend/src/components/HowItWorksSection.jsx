const STEPS = [
  {
    step: "01",
    title: "Configure Your Session",
    description:
      "Choose your technical domain, topic focus, starting difficulty (Beginner, Intermediate, or Advanced), question count, and mode (Practice, Timed, or Adaptive).",
  },
  {
    step: "02",
    title: "Solve in the Interview Room",
    description:
      "Answer structured technical prompts inside a distraction-free workspace with a live countdown timer, progress bar, and optional progressive hints.",
  },
  {
    step: "03",
    title: "Dual-Engine Evaluation",
    description:
      "Your submission is scored out of 10 using deterministic keyword/component checks and structured AI rubric feedback highlighting missing concepts.",
  },
  {
    step: "04",
    title: "Review Report & Roadmap",
    description:
      "Receive a question-by-question breakdown, weak-topic alerts, historical trend charts, and recommended topics for your next practice session.",
  },
];

export default function HowItWorksSection() {
  return (
    <section
      id="how-it-works"
      className="border-b border-slate-800/80 bg-slate-900/40 py-16 sm:py-20"
    >
      <div className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8">
        <div className="max-w-2xl">
          <p className="text-xs font-mono uppercase tracking-wider text-sky-400">
            Workflow
          </p>
          <h2 className="mt-2 text-3xl font-bold tracking-tight text-white sm:text-4xl">
            How InterviewArena works
          </h2>
          <p className="mt-3 text-slate-400">
            A structured four-stage loop designed to turn every mock interview
            into actionable skill improvement.
          </p>
        </div>

        <div className="mt-10 grid gap-6 md:grid-cols-2 lg:grid-cols-4">
          {STEPS.map((item) => (
            <div
              key={item.step}
              className="relative rounded-xl border border-slate-800 bg-slate-950 p-6"
            >
              <span className="inline-block rounded-md border border-sky-500/30 bg-sky-500/10 px-2.5 py-1 font-mono text-xs font-semibold text-sky-300">
                STEP {item.step}
              </span>
              <h3 className="mt-4 text-lg font-semibold text-white">
                {item.title}
              </h3>
              <p className="mt-2 text-sm leading-relaxed text-slate-400">
                {item.description}
              </p>
            </div>
          ))}
        </div>
      </div>
    </section>
  );
}
