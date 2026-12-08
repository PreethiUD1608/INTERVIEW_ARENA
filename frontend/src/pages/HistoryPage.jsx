import { useEffect, useMemo, useState } from "react";
import { Link } from "react-router-dom";
import { History, PlayCircle, TrendingUp } from "lucide-react";
import {
  CartesianGrid,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import AppShell from "../components/AppShell";
import { fetchInterviewHistory } from "../api/interviews";

export default function HistoryPage() {
  const [items, setItems] = useState([]);
  const [domainFilter, setDomainFilter] = useState("All");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    let active = true;
    fetchInterviewHistory()
      .then((data) => {
        if (active) setItems(data);
      })
      .catch((err) => {
        if (active) setError(err.message || "Failed to load interview history.");
      })
      .finally(() => {
        if (active) setLoading(false);
      });
    return () => {
      active = false;
    };
  }, []);

  const domainOptions = useMemo(() => {
    const names = Array.from(new Set(items.map((item) => item.domain_name)));
    return ["All", ...names];
  }, [items]);

  const filteredItems = useMemo(() => {
    if (domainFilter === "All") return items;
    return items.filter((item) => item.domain_name === domainFilter);
  }, [items, domainFilter]);

  const trendData = useMemo(() => {
    return [...filteredItems]
      .filter((item) => item.status === "completed" && item.overall_score !== null)
      .reverse()
      .map((item, idx) => ({
        attempt: `#${item.id}`,
        order: idx + 1,
        score: item.overall_score,
        domain: item.domain_name,
      }));
  }, [filteredItems]);

  return (
    <AppShell>
      <div className="space-y-6">
        <div className="flex flex-wrap items-center justify-between gap-4">
          <div>
            <p className="text-xs font-mono uppercase tracking-wider text-sky-400">
              Attempt Archive
            </p>
            <h1 className="mt-1 text-2xl font-bold text-white">
              Interview History & Score Progression
            </h1>
          </div>

          <div className="flex items-center gap-3">
            {domainOptions.length > 1 && (
              <select
                aria-label="Filter by domain"
                value={domainFilter}
                onChange={(e) => setDomainFilter(e.target.value)}
                className="rounded-lg border border-slate-700 bg-slate-900 px-3 py-2 text-xs text-slate-200 focus:border-sky-500 focus:outline-none"
              >
                {domainOptions.map((opt) => (
                  <option key={opt} value={opt}>
                    {opt === "All" ? "All Domains" : opt}
                  </option>
                ))}
              </select>
            )}
            <Link
              to="/interview/new"
              className="inline-flex items-center gap-2 rounded-lg bg-sky-500 px-4 py-2 text-xs font-semibold text-slate-950 hover:bg-sky-400"
            >
              <PlayCircle className="h-4 w-4" />
              New Interview
            </Link>
          </div>
        </div>

        {trendData.length > 0 && (
          <section className="rounded-xl border border-slate-800 bg-slate-900/70 p-6">
            <div className="mb-4 flex items-center gap-2 text-sm font-semibold text-white">
              <TrendingUp className="h-4 w-4 text-sky-400" />
              Performance Improvement Over Time
            </div>
            <div className="h-56 w-full">
              <ResponsiveContainer width="100%" height="100%">
                <LineChart data={trendData}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#1E293B" />
                  <XAxis
                    dataKey="attempt"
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
                  <Line
                    type="monotone"
                    dataKey="score"
                    name="Overall Score"
                    stroke="#38BDF8"
                    strokeWidth={2.5}
                    dot={{ r: 4, fill: "#38BDF8" }}
                  />
                </LineChart>
              </ResponsiveContainer>
            </div>
          </section>
        )}

        {loading ? (
          <div className="py-12 text-center text-sm font-mono text-slate-400">
            Loading history...
          </div>
        ) : error ? (
          <div className="rounded-xl border border-red-500/40 bg-red-500/10 p-5 text-xs text-red-300">
            {error}
          </div>
        ) : filteredItems.length === 0 ? (
          <div className="rounded-xl border border-dashed border-slate-800 bg-slate-900/50 p-10 text-center">
            <History className="mx-auto h-8 w-8 text-slate-600" />
            <p className="mt-3 text-sm font-medium text-slate-300">
              No interview sessions recorded yet
            </p>
            <p className="mt-1 text-xs text-slate-500">
              Start a mock interview to track your progress across domains.
            </p>
          </div>
        ) : (
          <div className="overflow-x-auto rounded-xl border border-slate-800 bg-slate-900/70 p-4">
            <table className="w-full text-left text-xs">
              <thead>
                <tr className="border-b border-slate-800 font-mono text-slate-400">
                  <th className="py-2.5 pr-4">Session</th>
                  <th className="py-2.5 pr-4">Date</th>
                  <th className="py-2.5 pr-4">Domain</th>
                  <th className="py-2.5 pr-4">Topic</th>
                  <th className="py-2.5 pr-4">Difficulty</th>
                  <th className="py-2.5 pr-4">Mode</th>
                  <th className="py-2.5 pr-4">Score</th>
                  <th className="py-2.5 text-right">Action</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-800/70 text-slate-300">
                {filteredItems.map((item) => (
                  <tr key={item.id} className="hover:bg-slate-950/40">
                    <td className="py-3 pr-4 font-mono text-slate-400">
                      #{item.id}
                    </td>
                    <td className="py-3 pr-4 font-mono">
                      {new Date(item.started_at).toLocaleDateString()}
                    </td>
                    <td className="py-3 pr-4 font-medium text-white">
                      {item.domain_name}
                    </td>
                    <td className="py-3 pr-4">{item.topic}</td>
                    <td className="py-3 pr-4">{item.difficulty}</td>
                    <td className="py-3 pr-4 font-mono">{item.mode}</td>
                    <td className="py-3 pr-4 font-mono text-sky-300">
                      {item.overall_score !== null
                        ? `${item.overall_score}/10`
                        : item.status}
                    </td>
                    <td className="py-3 text-right">
                      <Link
                        to={
                          item.status === "completed"
                            ? `/report/${item.id}`
                            : `/interview/${item.id}`
                        }
                        className="font-medium text-sky-400 hover:text-sky-300"
                      >
                        {item.status === "completed" ? "View Report" : "Resume"}
                      </Link>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </AppShell>
  );
}
