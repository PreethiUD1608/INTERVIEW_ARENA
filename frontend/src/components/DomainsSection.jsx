import { Link } from "react-router-dom";
import {
  ArrowUpRight,
  Binary,
  Cpu,
  Database,
  Globe,
  Layers,
  Server,
} from "lucide-react";

const DOMAINS = [
  {
    icon: Binary,
    name: "Data Structures & Algorithms",
    slug: "dsa",
    levels: "Beginner • Intermediate • Advanced",
    topics: ["Arrays & Hashing", "Trees & Graphs", "Dynamic Programming", "Sorting & Searching"],
  },
  {
    icon: Server,
    name: "Python & FastAPI Backend",
    slug: "python-backend",
    levels: "Beginner • Intermediate • Advanced",
    topics: ["REST APIs", "Async I/O", "JWT Auth", "Dependency Injection"],
  },
  {
    icon: Database,
    name: "Databases & SQL",
    slug: "databases-sql",
    levels: "Beginner • Intermediate • Advanced",
    topics: ["Normalization", "Joins & Aggregations", "Indexing", "ACID Transactions"],
  },
  {
    icon: Cpu,
    name: "Operating Systems",
    slug: "operating-systems",
    levels: "Beginner • Intermediate • Advanced",
    topics: ["Processes & Threads", "Deadlocks", "CPU Scheduling", "Virtual Memory"],
  },
  {
    icon: Globe,
    name: "Computer Networks",
    slug: "computer-networks",
    levels: "Beginner • Intermediate • Advanced",
    topics: ["TCP/UDP", "HTTP/HTTPS & TLS", "DNS Resolution", "Load Balancing"],
  },
  {
    icon: Layers,
    name: "OOP & System Design",
    slug: "system-design",
    levels: "Intermediate • Advanced",
    topics: ["SOLID Principles", "Caching Strategies", "Rate Limiting", "Scalable APIs"],
  },
];

export default function DomainsSection() {
  return (
    <section
      id="domains"
      className="border-b border-slate-800/80 bg-slate-950 py-16 sm:py-20"
    >
      <div className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8">
        <div className="flex flex-col justify-between gap-4 sm:flex-row sm:items-end">
          <div className="max-w-2xl">
            <p className="text-xs font-mono uppercase tracking-wider text-sky-400">
              Supported Technical Domains
            </p>
            <h2 className="mt-2 text-3xl font-bold tracking-tight text-white sm:text-4xl">
              Practice across core CS and engineering tracks
            </h2>
            <p className="mt-3 text-slate-400">
              Start with curated question banks per domain and expand seamlessly
              with AI-generated follow-up prompts.
            </p>
          </div>
          <Link
            to="/register"
            className="inline-flex items-center gap-1.5 self-start rounded-lg border border-sky-500/40 bg-sky-500/10 px-4 py-2 text-sm font-medium text-sky-300 transition hover:bg-sky-500/20 sm:self-auto"
          >
            Start Interview
            <ArrowUpRight className="h-4 w-4" />
          </Link>
        </div>

        <div className="mt-10 grid gap-5 sm:grid-cols-2 lg:grid-cols-3">
          {DOMAINS.map((domain) => {
            const Icon = domain.icon;
            return (
              <div
                key={domain.slug}
                className="flex flex-col justify-between rounded-xl border border-slate-800 bg-slate-900/60 p-6 transition hover:border-slate-700"
              >
                <div>
                  <div className="flex items-center gap-3">
                    <div className="flex h-10 w-10 items-center justify-center rounded-lg border border-slate-700 bg-slate-950 text-sky-400">
                      <Icon className="h-5 w-5" />
                    </div>
                    <div>
                      <h3 className="font-semibold text-white">{domain.name}</h3>
                      <p className="text-xs font-mono text-slate-400">
                        {domain.levels}
                      </p>
                    </div>
                  </div>

                  <div className="mt-4 flex flex-wrap gap-2">
                    {domain.topics.map((topic) => (
                      <span
                        key={topic}
                        className="rounded-md border border-slate-800 bg-slate-950 px-2.5 py-1 text-xs text-slate-300"
                      >
                        {topic}
                      </span>
                    ))}
                  </div>
                </div>

                <div className="mt-5 border-t border-slate-800/80 pt-4">
                  <Link
                    to="/register"
                    className="inline-flex items-center gap-1 text-xs font-semibold text-sky-400 transition hover:text-sky-300"
                  >
                    Configure {domain.name} session
                    <ArrowUpRight className="h-3.5 w-3.5" />
                  </Link>
                </div>
              </div>
            );
          })}
        </div>
      </div>
    </section>
  );
}
