import { Flame } from "lucide-react";

export function getStreakTier(streak) {
  if (streak >= 14) return { label: "Inferno", ring: "from-red-500 via-orange-500 to-amber-400" };
  if (streak >= 7) return { label: "On Fire", ring: "from-orange-500 via-amber-400 to-yellow-400" };
  if (streak >= 3) return { label: "Blazing", ring: "from-orange-500 to-amber-400" };
  if (streak >= 1) return { label: "Ignited", ring: "from-amber-500 to-orange-500" };
  return { label: "Start Today", ring: "from-slate-700 to-slate-600" };
}

export default function FireStreakBadge({ streak = 0, longest = 0 }) {
  const isLit = streak > 0;

  return (
    <div
      title={`Daily Streak: ${streak} day(s) • Best Streak: ${longest} day(s)`}
      className={`inline-flex items-center gap-1.5 rounded-full border px-3 py-1 text-xs font-mono transition ${
        isLit
          ? "border-orange-500/50 bg-gradient-to-r from-orange-500/20 via-amber-500/15 to-red-500/20 text-orange-200 shadow-[0_0_16px_rgba(249,115,22,0.35)]"
          : "border-slate-800 bg-slate-900 text-slate-400"
      }`}
    >
      <Flame
        className={`h-3.5 w-3.5 ${
          isLit
            ? "fill-orange-500 text-amber-300 animate-pulse"
            : "text-slate-500"
        }`}
      />
      <span className="font-semibold">
        {streak} {streak === 1 ? "Day" : "Days"}
      </span>
    </div>
  );
}
