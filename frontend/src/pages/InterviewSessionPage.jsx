import { useEffect, useRef, useState } from "react";
import { Link, useLocation, useNavigate, useParams } from "react-router-dom";
import {
  AlertTriangle,
  ArrowLeft,
  ArrowRight,
  CheckCircle2,
  Clock,
  Code2,
  Flag,
  Lightbulb,
  RotateCcw,
  Send,
  SlidersHorizontal,
  Sparkles,
} from "lucide-react";
import AppShell from "../components/AppShell";
import {
  endInterviewSession,
  fetchInterviewSession,
  fetchNextQuestion,
  submitInterviewAnswer,
} from "../api/interviews";

const CODING_LANGUAGES = ["Python", "C++", "Java", "JavaScript", "C"];

const LANGUAGE_TEMPLATES = {
  Python: "def solve():\n    # Write your Python solution here\n    pass\n",
  "C++":
    "#include <bits/stdc++.h>\nusing namespace std;\n\nclass Solution {\npublic:\n    // Write your C++ solution here\n};\n",
  Java:
    "import java.util.*;\n\nclass Solution {\n    // Write your Java solution here\n}\n",
  JavaScript:
    "function solve() {\n    // Write your JavaScript solution here\n}\n",
  C: "#include <stdio.h>\n\n// Write your C solution here\n",
};

function isTemplateText(text) {
  const trimmed = (text || "").trim();
  if (!trimmed) return true;
  return Object.values(LANGUAGE_TEMPLATES).some(
    (tpl) => tpl.trim() === trimmed
  );
}

function isDsaDomain(domainName) {
  const lower = (domainName || "").toLowerCase();
  return lower.includes("data structures") || lower.includes("dsa");
}

function formatClock(totalSeconds) {
  const safe = Math.max(0, totalSeconds);
  const mins = Math.floor(safe / 60);
  const secs = safe % 60;
  return `${String(mins).padStart(2, "0")}:${String(secs).padStart(2, "0")}`;
}

export default function InterviewSessionPage() {
  const { sessionId } = useParams();
  const location = useLocation();
  const navigate = useNavigate();
  const initialData = location.state?.initialSessionData || null;
  const initialLang = location.state?.preferredLanguage || "Python";

  const [sessionData, setSessionData] = useState(initialData);
  const [selectedLanguage, setSelectedLanguage] = useState(initialLang);
  const [codeMode, setCodeMode] = useState(() =>
    initialData ? isDsaDomain(initialData.session.domain_name) : false
  );
  const [answerText, setAnswerText] = useState(() =>
    initialData && isDsaDomain(initialData.session.domain_name)
      ? LANGUAGE_TEMPLATES[initialLang] || LANGUAGE_TEMPLATES.Python
      : ""
  );
  const [hintIndex, setHintIndex] = useState(0);
  const [evaluationMode, setEvaluationMode] = useState("auto");
  const [evaluation, setEvaluation] = useState(
    initialData?.latest_evaluation || null
  );
  const [adaptationNote, setAdaptationNote] = useState("");
  const [remainingSeconds, setRemainingSeconds] = useState(null);
  const [questionSeconds, setQuestionSeconds] = useState(0);

  const [loading, setLoading] = useState(!initialData);
  const [submitting, setSubmitting] = useState(false);
  const [advancing, setAdvancing] = useState(false);
  const [ending, setEnding] = useState(false);
  const [error, setError] = useState("");

  const autoEndedRef = useRef(false);

  useEffect(() => {
    if (initialData && String(initialData.session.id) === String(sessionId)) {
      if (initialData.session.status === "completed") {
        navigate(`/report/${sessionId}`, { replace: true });
        return;
      }
      const dsa = isDsaDomain(initialData.session.domain_name);
      setCodeMode(dsa);
      if (dsa && !initialData.latest_evaluation) {
        setAnswerText(
          LANGUAGE_TEMPLATES[initialLang] || LANGUAGE_TEMPLATES.Python
        );
      }
      setEvaluation(initialData.latest_evaluation || null);
      setRemainingSeconds(initialData.session.duration_minutes * 60);
      return;
    }

    let active = true;
    setLoading(true);
    fetchInterviewSession(sessionId)
      .then((data) => {
        if (!active) return;
        if (data.session.status === "completed") {
          navigate(`/report/${sessionId}`, { replace: true });
          return;
        }
        const dsa = isDsaDomain(data.session.domain_name);
        setSessionData(data);
        setCodeMode(dsa);
        if (dsa && !data.latest_evaluation) {
          setAnswerText(
            LANGUAGE_TEMPLATES[selectedLanguage] || LANGUAGE_TEMPLATES.Python
          );
        }
        setEvaluation(data.latest_evaluation || null);
        setRemainingSeconds(data.session.duration_minutes * 60);
      })
      .catch((err) => {
        if (active) setError(err.message || "Unable to load interview session.");
      })
      .finally(() => {
        if (active) setLoading(false);
      });

    return () => {
      active = false;
    };
  }, [sessionId, initialData, initialLang, navigate]);

  useEffect(() => {
    if (!sessionData || sessionData.session.status === "completed") return undefined;

    const timer = setInterval(() => {
      setQuestionSeconds((prev) => prev + 1);
      setRemainingSeconds((prev) => {
        if (prev === null) return null;
        if (prev <= 1) return 0;
        return prev - 1;
      });
    }, 1000);

    return () => clearInterval(timer);
  }, [sessionData]);

  useEffect(() => {
    if (
      remainingSeconds === 0 &&
      sessionData?.session?.mode === "Timed" &&
      !autoEndedRef.current
    ) {
      autoEndedRef.current = true;
      endInterviewSession(sessionId)
        .then(() => navigate(`/report/${sessionId}`, { replace: true }))
        .catch(() => {});
    }
  }, [remainingSeconds, sessionData, sessionId, navigate]);

  const handleLanguageChange = (newLang) => {
    setSelectedLanguage(newLang);
    if (codeMode && isTemplateText(answerText)) {
      setAnswerText(LANGUAGE_TEMPLATES[newLang] || "");
    }
  };

  const handleResetTemplate = () => {
    setAnswerText(LANGUAGE_TEMPLATES[selectedLanguage] || "");
  };

  const handleToggleCodeMode = (enableCode) => {
    setCodeMode(enableCode);
    if (enableCode && !answerText.trim()) {
      setAnswerText(LANGUAGE_TEMPLATES[selectedLanguage] || "");
    } else if (!enableCode && isTemplateText(answerText)) {
      setAnswerText("");
    }
  };

  const handleEditorKeyDown = (e) => {
    if (codeMode && e.key === "Tab") {
      e.preventDefault();
      const target = e.target;
      const start = target.selectionStart;
      const end = target.selectionEnd;
      const updated =
        answerText.substring(0, start) + "    " + answerText.substring(end);
      setAnswerText(updated);
      requestAnimationFrame(() => {
        target.selectionStart = target.selectionEnd = start + 4;
      });
    }
  };

  const handleSubmitAnswer = async (e) => {
    if (e) e.preventDefault();
    if (!sessionData || evaluation) return;

    if (!answerText.trim() || (codeMode && isTemplateText(answerText))) {
      setError(
        codeMode
          ? `Please write your ${selectedLanguage} code solution before submitting.`
          : "Please enter an explanation before submitting."
      );
      return;
    }

    setError("");
    setSubmitting(true);
    try {
      const result = await submitInterviewAnswer(sessionId, {
        question_id: sessionData.current_question.id,
        answer_text: answerText,
        hints_used: hintIndex,
        time_taken_seconds: questionSeconds,
        evaluation_mode: evaluationMode,
        programming_language: codeMode ? selectedLanguage : null,
      });
      setEvaluation(result);
    } catch (err) {
      setError(err.message || "Failed to evaluate answer.");
    } finally {
      setSubmitting(false);
    }
  };

  const handleNextQuestion = async () => {
    setError("");
    setAdvancing(true);
    try {
      const nextData = await fetchNextQuestion(sessionId);
      setSessionData((prev) => ({
        ...prev,
        session: nextData.session,
        current_question: nextData.current_question,
        question_number: nextData.question_number,
      }));
      setAdaptationNote(nextData.adaptation_note || "");
      setAnswerText(
        codeMode ? LANGUAGE_TEMPLATES[selectedLanguage] || "" : ""
      );
      setHintIndex(0);
      setEvaluation(null);
      setQuestionSeconds(0);
    } catch (err) {
      setError(err.message || "Unable to load next question.");
    } finally {
      setAdvancing(false);
    }
  };

  const handleEndInterview = async () => {
    setError("");
    setEnding(true);
    try {
      await endInterviewSession(sessionId);
      navigate(`/report/${sessionId}`, { replace: true });
    } catch (err) {
      setError(err.message || "Failed to finalize interview.");
      setEnding(false);
    }
  };

  if (loading) {
    return (
      <AppShell>
        <div className="flex items-center justify-center py-20 text-sm font-mono text-slate-400">
          Preparing Interview Room...
        </div>
      </AppShell>
    );
  }

  if (!sessionData) {
    return (
      <AppShell>
        <div className="rounded-xl border border-red-500/40 bg-red-500/10 p-6 text-sm text-red-300 space-y-4">
          <p>{error || "Interview session not found."}</p>
          <Link
            to="/dashboard"
            className="inline-flex items-center gap-1.5 text-xs font-semibold text-sky-400"
          >
            <ArrowLeft className="h-3.5 w-3.5" />
            Return to Dashboard
          </Link>
        </div>
      </AppShell>
    );
  }

  const { session, current_question: question, question_number } = sessionData;
  const hints = question?.hints || [];
  const progressPct = Math.round(
    (question_number / Math.max(1, session.total_questions)) * 100
  );
  const isLowTime = remainingSeconds !== null && remainingSeconds <= 120;
  const lineCount = answerText ? answerText.split("\n").length : 0;
  const wordCount = answerText.trim()
    ? answerText.trim().split(/\s+/).length
    : 0;

  return (
    <AppShell>
      <div className="space-y-6">
        {/* Top Workspace Bar */}
        <div className="rounded-xl border border-slate-800 bg-slate-900/90 p-4 sm:p-5">
          <div className="flex flex-wrap items-center justify-between gap-4">
            <div>
              <div className="flex items-center gap-2 text-xs font-mono text-sky-400">
                <span>{session.domain_name}</span>
                <span>•</span>
                <span>Session #{session.id}</span>
              </div>
              <h1 className="mt-1 text-lg font-bold text-white sm:text-xl">
                Question {question_number} of {session.total_questions}
              </h1>
            </div>

            <div className="flex flex-wrap items-center gap-2.5 text-xs font-mono">
              <span className="inline-flex items-center gap-1.5 rounded-lg border border-slate-700 bg-slate-950 px-3 py-1.5 text-slate-200">
                <SlidersHorizontal className="h-3.5 w-3.5 text-sky-400" />
                {session.mode} • {session.current_difficulty}
              </span>

              <span
                className={`inline-flex items-center gap-1.5 rounded-lg border px-3 py-1.5 ${
                  isLowTime
                    ? "border-red-500/40 bg-red-500/10 text-red-300"
                    : "border-slate-700 bg-slate-950 text-amber-300"
                }`}
              >
                <Clock className="h-3.5 w-3.5" />
                {remainingSeconds !== null
                  ? formatClock(remainingSeconds)
                  : `${session.duration_minutes}:00`}
              </span>

              <button
                type="button"
                onClick={handleEndInterview}
                disabled={ending}
                className="inline-flex items-center gap-1.5 rounded-lg border border-red-500/40 bg-red-500/10 px-3 py-1.5 font-semibold text-red-300 transition hover:bg-red-500/20 disabled:opacity-50"
              >
                <Flag className="h-3.5 w-3.5" />
                {ending ? "Ending..." : "End Interview"}
              </button>
            </div>
          </div>

          <div className="mt-4 h-1.5 w-full overflow-hidden rounded-full bg-slate-800">
            <div
              className="h-full rounded-full bg-sky-400 transition-all duration-300"
              style={{ width: `${progressPct}%` }}
            />
          </div>
        </div>

        {adaptationNote && (
          <div className="flex items-center gap-2 rounded-lg border border-sky-500/30 bg-sky-500/10 px-4 py-2.5 text-xs font-mono text-sky-200">
            <Sparkles className="h-4 w-4 shrink-0 text-sky-400" />
            Adaptive Engine: {adaptationNote}
          </div>
        )}

        {error && (
          <div className="rounded-lg border border-red-500/40 bg-red-500/10 px-4 py-3 text-xs text-red-300">
            {error}
          </div>
        )}

        <div className="grid gap-6 lg:grid-cols-12">
          {/* Question + Code/Answer Editor Column */}
          <div className="space-y-5 lg:col-span-7">
            <section className="rounded-xl border border-slate-800 bg-slate-900 p-6 space-y-4">
              <div className="flex flex-wrap items-center justify-between gap-2 text-xs font-mono">
                <span className="rounded border border-slate-700 bg-slate-950 px-2.5 py-0.5 text-slate-300">
                  Topic: {question.topic}
                </span>
                <div className="flex items-center gap-2">
                  <span className="rounded bg-sky-500/15 px-2.5 py-0.5 text-sky-300">
                    {question.difficulty}
                  </span>
                  {question.source === "ai" && (
                    <span className="rounded bg-purple-500/15 px-2.5 py-0.5 text-purple-300">
                      AI Generated
                    </span>
                  )}
                </div>
              </div>

              <p className="whitespace-pre-line text-sm font-medium leading-relaxed text-white sm:text-base">
                {question.question_text}
              </p>

              {hints.length > 0 && (
                <div className="space-y-2 border-t border-slate-800 pt-4">
                  <button
                    type="button"
                    onClick={() =>
                      setHintIndex((prev) => Math.min(prev + 1, hints.length))
                    }
                    disabled={hintIndex >= hints.length || Boolean(evaluation)}
                    className="inline-flex items-center gap-1.5 rounded-lg border border-amber-500/30 bg-amber-500/10 px-3 py-1.5 text-xs font-mono text-amber-300 transition hover:bg-amber-500/20 disabled:opacity-50"
                  >
                    <Lightbulb className="h-3.5 w-3.5" />
                    {hintIndex < hints.length
                      ? `Show Hint (${hintIndex}/${hints.length})`
                      : "All Hints Shown"}
                  </button>

                  {hintIndex > 0 && (
                    <div className="space-y-2">
                      {hints.slice(0, hintIndex).map((hint, idx) => (
                        <div
                          key={idx}
                          className="rounded-lg border border-amber-500/25 bg-amber-500/5 px-3.5 py-2.5 text-xs text-amber-200"
                        >
                          <span className="font-semibold">Hint {idx + 1}:</span>{" "}
                          {hint}
                        </div>
                      ))}
                    </div>
                  )}
                </div>
              )}
            </section>

            <form
              onSubmit={handleSubmitAnswer}
              className="rounded-xl border border-slate-800 bg-slate-900 p-6 space-y-4"
            >
              {/* Editor Toolbar with Language Option */}
              <div className="flex flex-wrap items-center justify-between gap-3 border-b border-slate-800 pb-3">
                <div className="flex flex-wrap items-center gap-2">
                  <button
                    type="button"
                    disabled={Boolean(evaluation)}
                    onClick={() => handleToggleCodeMode(true)}
                    className={`inline-flex items-center gap-1.5 rounded-md px-2.5 py-1 text-xs font-mono transition ${
                      codeMode
                        ? "border border-sky-500/40 bg-sky-500/15 text-sky-300"
                        : "border border-slate-800 bg-slate-950 text-slate-400 hover:text-slate-200"
                    }`}
                  >
                    <Code2 className="h-3.5 w-3.5" />
                    Code Editor
                  </button>
                  <button
                    type="button"
                    disabled={Boolean(evaluation)}
                    onClick={() => handleToggleCodeMode(false)}
                    className={`rounded-md px-2.5 py-1 text-xs font-mono transition ${
                      !codeMode
                        ? "border border-sky-500/40 bg-sky-500/15 text-sky-300"
                        : "border border-slate-800 bg-slate-950 text-slate-400 hover:text-slate-200"
                    }`}
                  >
                    Written Notes
                  </button>

                  {codeMode && (
                    <select
                      aria-label="Programming language"
                      value={selectedLanguage}
                      onChange={(e) => handleLanguageChange(e.target.value)}
                      disabled={Boolean(evaluation)}
                      className="rounded-md border border-emerald-500/40 bg-slate-950 px-2.5 py-1 text-xs font-mono text-emerald-300 focus:border-emerald-400 focus:outline-none"
                    >
                      {CODING_LANGUAGES.map((lang) => (
                        <option key={lang} value={lang}>
                          {lang}
                        </option>
                      ))}
                    </select>
                  )}
                </div>

                <div className="flex items-center gap-2.5 text-xs">
                  {codeMode && !evaluation && (
                    <button
                      type="button"
                      onClick={handleResetTemplate}
                      className="inline-flex items-center gap-1 rounded border border-slate-700 bg-slate-950 px-2 py-1 font-mono text-[11px] text-slate-400 hover:text-slate-200"
                      title="Reset starter template"
                    >
                      <RotateCcw className="h-3 w-3" />
                      Template
                    </button>
                  )}
                  <select
                    aria-label="Evaluation engine"
                    value={evaluationMode}
                    onChange={(e) => setEvaluationMode(e.target.value)}
                    disabled={Boolean(evaluation)}
                    className="rounded-md border border-slate-700 bg-slate-950 px-2.5 py-1 text-xs font-mono text-slate-300 focus:border-sky-500 focus:outline-none"
                  >
                    <option value="auto">Auto (AI + Rule Fallback)</option>
                    <option value="rule_based">Rule-Based Engine</option>
                  </select>
                </div>
              </div>

              <textarea
                id="interview-answer"
                rows={12}
                spellCheck={!codeMode}
                value={answerText}
                onChange={(e) => setAnswerText(e.target.value)}
                onKeyDown={handleEditorKeyDown}
                disabled={Boolean(evaluation) || submitting}
                placeholder={
                  codeMode
                    ? `Write your ${selectedLanguage} solution here (Tab inserts 4 spaces)...`
                    : "Write a structured technical explanation covering definitions, how it works, edge cases, and trade-offs..."
                }
                className="w-full rounded-lg border border-slate-700 bg-slate-950 p-4 font-mono text-sm leading-relaxed text-slate-100 placeholder-slate-600 focus:border-sky-500 focus:outline-none disabled:opacity-75"
              />

              <div className="flex flex-wrap items-center justify-between gap-3">
                <span className="text-xs font-mono text-slate-500">
                  {codeMode
                    ? `${selectedLanguage} • ${lineCount} lines • `
                    : `${wordCount} words • `}
                  Elapsed: {formatClock(questionSeconds)}
                </span>

                <div className="flex items-center gap-3">
                  {!evaluation ? (
                    <button
                      type="submit"
                      disabled={submitting}
                      className="inline-flex items-center gap-2 rounded-lg bg-sky-500 px-5 py-2.5 text-sm font-semibold text-slate-950 transition hover:bg-sky-400 disabled:opacity-60"
                    >
                      <Send className="h-4 w-4" />
                      {submitting ? "Evaluating..." : "Submit Answer"}
                    </button>
                  ) : evaluation.has_more_questions ? (
                    <button
                      type="button"
                      onClick={handleNextQuestion}
                      disabled={advancing}
                      className="inline-flex items-center gap-2 rounded-lg bg-emerald-500 px-5 py-2.5 text-sm font-semibold text-slate-950 transition hover:bg-emerald-400 disabled:opacity-60"
                    >
                      {advancing ? "Loading Next..." : "Next Question"}
                      <ArrowRight className="h-4 w-4" />
                    </button>
                  ) : (
                    <button
                      type="button"
                      onClick={handleEndInterview}
                      disabled={ending}
                      className="inline-flex items-center gap-2 rounded-lg bg-sky-500 px-5 py-2.5 text-sm font-semibold text-slate-950 transition hover:bg-sky-400 disabled:opacity-60"
                    >
                      <CheckCircle2 className="h-4 w-4" />
                      {ending ? "Generating Report..." : "Finish & View Report"}
                    </button>
                  )}
                </div>
              </div>
            </form>
          </div>

          {/* Live Evaluation Feedback Column */}
          <aside className="lg:col-span-5">
            <div className="rounded-xl border border-slate-800 bg-slate-900 p-6 space-y-5">
              <div className="flex items-center justify-between">
                <h2 className="text-base font-semibold text-white">
                  Evaluation & Feedback
                </h2>
                {evaluation && (
                  <span className="rounded-full border border-sky-500/30 bg-sky-500/10 px-2.5 py-0.5 text-[11px] font-mono text-sky-300">
                    {evaluation.evaluation_method === "ai"
                      ? "AI Evaluated"
                      : "Rule-Based"}
                  </span>
                )}
              </div>

              {!evaluation ? (
                <div className="rounded-lg border border-dashed border-slate-800 bg-slate-950/60 p-8 text-center text-xs text-slate-400 space-y-2">
                  <p className="font-medium text-slate-300">
                    {codeMode
                      ? `Write your ${selectedLanguage} solution and submit to run evaluation`
                      : "Submit your answer to view structured feedback"}
                  </p>
                  <p>
                    You will receive a score out of 10, correctness &
                    completeness ratings, missing concepts, and a clean
                    reference solution.
                  </p>
                </div>
              ) : (
                <div className="space-y-4 text-xs">
                  <div className="grid grid-cols-3 gap-3">
                    <div className="rounded-lg border border-slate-800 bg-slate-950 p-3 text-center">
                      <p className="text-slate-400">Overall</p>
                      <p className="mt-1 font-mono text-xl font-bold text-sky-400">
                        {evaluation.score}/10
                      </p>
                    </div>
                    <div className="rounded-lg border border-slate-800 bg-slate-950 p-3 text-center">
                      <p className="text-slate-400">Correctness</p>
                      <p className="mt-1 font-mono text-xl font-bold text-emerald-400">
                        {evaluation.correctness}
                      </p>
                    </div>
                    <div className="rounded-lg border border-slate-800 bg-slate-950 p-3 text-center">
                      <p className="text-slate-400">Completeness</p>
                      <p className="mt-1 font-mono text-xl font-bold text-amber-300">
                        {evaluation.completeness}
                      </p>
                    </div>
                  </div>

                  {evaluation.adaptive_preview && (
                    <div className="rounded-lg border border-sky-500/30 bg-sky-500/10 px-3 py-2 font-mono text-sky-200">
                      Next step: {evaluation.adaptive_preview}
                    </div>
                  )}

                  <div>
                    <p className="font-semibold text-emerald-400">Strengths</p>
                    <ul className="mt-1.5 list-disc space-y-1 pl-4 text-slate-300">
                      {evaluation.strengths.map((s, i) => (
                        <li key={i}>{s}</li>
                      ))}
                    </ul>
                  </div>

                  <div>
                    <p className="font-semibold text-amber-300">Weaknesses</p>
                    <ul className="mt-1.5 list-disc space-y-1 pl-4 text-slate-300">
                      {evaluation.weaknesses.map((w, i) => (
                        <li key={i}>{w}</li>
                      ))}
                    </ul>
                  </div>

                  {evaluation.missing_concepts.length > 0 && (
                    <div>
                      <p className="inline-flex items-center gap-1 font-semibold text-red-300">
                        <AlertTriangle className="h-3.5 w-3.5" />
                        Missing Concepts
                      </p>
                      <div className="mt-1.5 flex flex-wrap gap-1.5">
                        {evaluation.missing_concepts.map((mc, i) => (
                          <span
                            key={i}
                            className="rounded border border-red-500/30 bg-red-500/10 px-2 py-0.5 text-[11px] text-red-200"
                          >
                            {mc}
                          </span>
                        ))}
                      </div>
                    </div>
                  )}

                  <div className="rounded-lg border border-slate-800 bg-slate-950 p-3.5">
                    <p className="font-semibold text-sky-300">
                      Suggested Improved Solution
                    </p>
                    <pre className="mt-2 overflow-x-auto whitespace-pre-wrap font-mono text-[11px] leading-relaxed text-slate-200">
                      {evaluation.suggested_answer}
                    </pre>
                  </div>
                </div>
              )}
            </div>
          </aside>
        </div>
      </div>
    </AppShell>
  );
}
