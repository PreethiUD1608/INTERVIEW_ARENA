"""Streamlit frontend for InterviewArena – Interactive Mock Interview Simulator."""

import os
import subprocess
import sys
import time
from pathlib import Path
from typing import Any, Dict, Optional

import altair as alt
import pandas as pd
import requests
import streamlit as st

API_BASE_URL = os.getenv("INTERVIEW_ARENA_API_URL", "http://127.0.0.1:8000/api")
BACKEND_DIR = Path(__file__).resolve().parent / "backend"

CODING_LANGUAGES = ["Python", "C++", "Java", "JavaScript", "C"]
LANGUAGE_TEMPLATES = {
    "Python": "def solve():\n    # Write your Python solution here\n    pass\n",
    "C++": "#include <bits/stdc++.h>\nusing namespace std;\n\nclass Solution {\npublic:\n    // Write your C++ solution here\n};\n",
    "Java": "import java.util.*;\n\nclass Solution {\n    // Write your Java solution here\n}\n",
    "JavaScript": "function solve() {\n    // Write your JavaScript solution here\n}\n",
    "C": "#include <stdio.h>\n\n// Write your C solution here\n",
}


st.set_page_config(
    page_title="InterviewArena – Mock Interview Simulator",
    page_icon="🔥",
    layout="wide",
    initial_sidebar_state="expanded",
)


def _is_backend_alive() -> bool:
    try:
        resp = requests.get(f"{API_BASE_URL}/health", timeout=2)
        return resp.status_code == 200
    except Exception:
        return False


@st.cache_resource
def ensure_backend_running() -> bool:
    """Start local FastAPI backend if not already listening on port 8000."""
    if _is_backend_alive():
        return True
    if not BACKEND_DIR.exists():
        return False

    subprocess.Popen(
        [
            sys.executable,
            "-m",
            "uvicorn",
            "app.main:app",
            "--host",
            "127.0.0.1",
            "--port",
            "8000",
        ],
        cwd=str(BACKEND_DIR),
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    for _ in range(15):
        if _is_backend_alive():
            return True
        time.sleep(0.5)
    return False


def api_call(
    method: str,
    path: str,
    payload: Optional[Dict[str, Any]] = None,
    params: Optional[Dict[str, Any]] = None,
) -> Any:
    """Send an authenticated JSON request to the FastAPI backend."""
    headers = {"Content-Type": "application/json"}
    token = st.session_state.get("token")
    if token:
        headers["Authorization"] = f"Bearer {token}"

    resp = requests.request(
        method=method,
        url=f"{API_BASE_URL}{path}",
        headers=headers,
        json=payload,
        params=params,
        timeout=30,
    )
    data = resp.json() if resp.content else {}
    if not resp.ok:
        detail = data.get("detail", f"Request failed ({resp.status_code})")
        if isinstance(detail, list):
            detail = " ".join(str(item.get("msg", item)) for item in detail)
        raise RuntimeError(str(detail))
    return data


def is_dsa_domain(domain_name: str) -> bool:
    lower = (domain_name or "").lower()
    return "data structures" in lower or "dsa" in lower


def streak_tier_label(streak: int) -> str:
    if streak >= 14:
        return "Inferno"
    if streak >= 7:
        return "On Fire"
    if streak >= 3:
        return "Blazing"
    if streak >= 1:
        return "Ignited"
    return "Start Today"


def init_state() -> None:
    defaults = {
        "token": None,
        "student": None,
        "page": "Home",
        "active_session": None,
        "hint_count": 0,
        "evaluation": None,
        "adaptation_note": "",
        "question_started_at": None,
        "session_started_at": None,
        "selected_language": "Python",
        "report_session_id": None,
        "prefill_domain_id": None,
        "prefill_topic": "All Topics",
        "prefill_difficulty": "Beginner",
    }
    for key, val in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = val


def sync_profile() -> None:
    if not st.session_state.get("token"):
        return
    try:
        st.session_state["student"] = api_call("GET", "/students/profile")
    except Exception:
        st.session_state["token"] = None
        st.session_state["student"] = None


def render_sidebar(health_data: Optional[Dict[str, Any]]) -> None:
    with st.sidebar:
        st.markdown("## `<IA />` InterviewArena")
        st.caption("Interactive Mock Interview Simulator")

        if health_data and health_data.get("database", {}).get("connected"):
            st.success("API Online • Supabase Connected")
        elif health_data:
            st.warning("API Online • Database Disconnected")
        else:
            st.error("API Offline")

        st.divider()

        student = st.session_state.get("student")
        if student:
            streak = student.get("current_streak", 0)
            longest = student.get("longest_streak", 0)
            tier = streak_tier_label(streak)

            st.markdown(
                f"""
                <div style="padding:12px;border-radius:10px;border:1px solid rgba(249,115,22,0.45);background:linear-gradient(135deg, rgba(249,115,22,0.16), rgba(15,23,42,0.95));margin-bottom:12px;">
                    <div style="font-size:11px;color:#fb923c;font-weight:700;text-transform:uppercase;">🔥 Daily Fire Streak • {tier}</div>
                    <div style="font-size:22px;font-weight:800;color:#ffffff;margin-top:2px;">{streak} {"Day" if streak == 1 else "Days"}</div>
                    <div style="font-size:11px;color:#cbd5e1;">Best Streak: {longest} {"Day" if longest == 1 else "Days"}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

            st.markdown(f"**{student['name']}**")
            st.caption(f"USN: `{student['usn']}` • Roll #{student['roll_number']}")

            nav_options = ["Dashboard", "New Interview", "History"]
            if st.session_state.get("active_session"):
                nav_options.insert(2, "Interview Room")
            if st.session_state.get("report_session_id"):
                nav_options.append("Performance Report")

            current_page = st.session_state.get("page", "Dashboard")
            if current_page not in nav_options:
                current_page = "Dashboard"

            chosen = st.radio(
                "Navigation",
                nav_options,
                index=nav_options.index(current_page),
                label_visibility="collapsed",
            )
            if chosen != current_page:
                st.session_state["page"] = chosen
                st.rerun()

            st.divider()
            if st.button("Sign Out", use_container_width=True):
                st.session_state["token"] = None
                st.session_state["student"] = None
                st.session_state["active_session"] = None
                st.session_state["evaluation"] = None
                st.session_state["page"] = "Home"
                st.rerun()
        else:
            nav_options = ["Home", "Sign In", "Register"]
            current_page = st.session_state.get("page", "Home")
            if current_page not in nav_options:
                current_page = "Home"
            chosen = st.radio(
                "Navigation",
                nav_options,
                index=nav_options.index(current_page),
                label_visibility="collapsed",
            )
            if chosen != current_page:
                st.session_state["page"] = chosen
                st.rerun()


def render_home() -> None:
    st.title("InterviewArena – Interactive Mock Interview Simulator")
    st.markdown(
        "Practice technical interviews across **DSA Coding**, **Python & FastAPI**, "
        "**Databases & SQL**, **Operating Systems**, **Computer Networks**, and **System Design** "
        "with adaptive difficulty, smart hints, and dual Rule + AI evaluation."
    )

    col1, col2, col3 = st.columns(3)
    col1.info("**Adaptive Engine**\n\nAutomatically scales difficulty up or down based on your score.")
    col2.info("**DSA Code Practice**\n\nSolve coding problems in Python, C++, Java, JavaScript, or C.")
    col3.info("**Fire Streak & Roadmap**\n\nTrack daily consistency and get targeted study recommendations.")

    c1, c2, _ = st.columns([1, 1, 4])
    if c1.button("Start Interview (Register)", type="primary", use_container_width=True):
        st.session_state["page"] = "Register"
        st.rerun()
    if c2.button("Sign In", use_container_width=True):
        st.session_state["page"] = "Sign In"
        st.rerun()

    st.subheader("Supported Technical Domains")
    try:
        domains = api_call("GET", "/domains")
        cols = st.columns(3)
        for idx, d in enumerate(domains):
            with cols[idx % 3]:
                with st.container(border=True):
                    st.markdown(f"**{d['name']}** (`{d['question_count']} Qs`)")
                    st.caption(d["description"])
                    st.caption("Topics: " + ", ".join(d.get("topics", [])))
    except Exception as exc:
        st.warning(f"Could not load domains: {exc}")


def render_login() -> None:
    st.title("Student Sign In")
    with st.form("login_form"):
        email = st.text_input("Email Address", placeholder="student@college.edu")
        password = st.text_input("Password", type="password")
        submitted = st.form_submit_button("Sign In", type="primary")

    if submitted:
        try:
            res = api_call("POST", "/auth/login", {"email": email.strip(), "password": password})
            st.session_state["token"] = res["access_token"]
            st.session_state["student"] = res["student"]
            st.session_state["page"] = "Dashboard"
            st.rerun()
        except Exception as exc:
            st.error(str(exc))


def render_register() -> None:
    st.title("Create Student Account")
    with st.form("register_form"):
        name = st.text_input("Full Name", placeholder="Preethi U D")
        email = st.text_input("Email Address", placeholder="preethi@college.edu")
        c1, c2 = st.columns(2)
        usn = c1.text_input("USN", placeholder="1TE25CS209")
        roll_number = c2.text_input("Roll Number", placeholder="28")
        c3, c4 = st.columns(2)
        password = c3.text_input("Password", type="password", help="Min 8 chars with letters and numbers")
        confirm = c4.text_input("Confirm Password", type="password")
        submitted = st.form_submit_button("Create Account", type="primary")

    if submitted:
        if password != confirm:
            st.error("Passwords do not match.")
            return
        try:
            res = api_call(
                "POST",
                "/auth/register",
                {
                    "name": name.strip(),
                    "email": email.strip(),
                    "usn": usn.strip().upper(),
                    "roll_number": roll_number.strip(),
                    "password": password,
                },
            )
            st.session_state["token"] = res["access_token"]
            st.session_state["student"] = res["student"]
            st.session_state["page"] = "Dashboard"
            st.rerun()
        except Exception as exc:
            st.error(str(exc))


def render_dashboard() -> None:
    try:
        dash = api_call("GET", "/performance/dashboard")
        domains = api_call("GET", "/domains")
    except Exception as exc:
        st.error(f"Failed to load dashboard: {exc}")
        return

    student = dash["student"]
    st.session_state["student"] = student
    streak = student.get("current_streak", 0)
    longest = student.get("longest_streak", 0)

    header_col1, header_col2 = st.columns([4, 1])
    with header_col1:
        st.title(f"Welcome, {student['name']}")
        st.caption(f"{student['email']} • USN: `{student['usn']}` • Roll No: `{student['roll_number']}`")
    with header_col2:
        st.write("")
        if st.button("Start New Interview", type="primary", use_container_width=True):
            st.session_state["page"] = "New Interview"
            st.rerun()

    # Fire Streak Banner + 7-Day Activity Strip
    with st.container(border=True):
        s_col1, s_col2 = st.columns([2, 3])
        with s_col1:
            st.markdown(f"### 🔥 {streak} {'Day' if streak == 1 else 'Days'} Active Streak")
            st.caption(
                f"Tier: **{streak_tier_label(streak)}** • Best Streak: **{longest} {'Day' if longest == 1 else 'Days'}**"
            )
        with s_col2:
            weekly = dash.get("weekly_streak", [])
            if weekly:
                day_cols = st.columns(len(weekly))
                for idx, day in enumerate(weekly):
                    flame = "🔥" if day["active"] else "⚪"
                    today_tag = " (Today)" if day["is_today"] else ""
                    day_cols[idx].markdown(
                        f"<div style='text-align:center;font-size:12px;'>"
                        f"<div>{day['label']}{today_tag}</div>"
                        f"<div style='font-size:20px;margin-top:4px;'>{flame}</div>"
                        f"</div>",
                        unsafe_allow_html=True,
                    )

    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Interviews Completed", dash["total_interviews_completed"], f"{dash['total_questions_answered']} answers")
    k2.metric("Average Score", f"{dash['average_score']}/10" if dash["average_score"] else "—")
    k3.metric("Strongest Domain", dash["strongest_domain"] or "Not enough data")
    k4.metric("Recommended Focus", len(dash["recommended_topics"]))

    left, right = st.columns([3, 2])
    with left:
        st.subheader("Domain-Wise Performance")
        domain_perf = dash.get("domain_performance", [])
        if not domain_perf:
            st.info("Complete your first mock interview to unlock domain score charts.")
        else:
            df = pd.DataFrame(domain_perf)
            chart = (
                alt.Chart(df)
                .mark_bar(cornerRadiusTopLeft=6, cornerRadiusTopRight=6, color="#38BDF8")
                .encode(
                    x=alt.X("domain_name:N", title="Domain"),
                    y=alt.Y("average_score:Q", scale=alt.Scale(domain=[0, 10]), title="Avg Score (/10)"),
                    tooltip=["domain_name", "average_score", "attempts_count"],
                )
                .properties(height=280)
            )
            st.altair_chart(chart, use_container_width=True)

    with right:
        st.subheader("Recommended Topics & Roadmap")
        recs = dash.get("recommended_topics", [])
        if not recs:
            st.caption("Pick any core domain to establish your baseline:")
            for dom in domains[:4]:
                if st.button(f"Practice {dom['name']}", key=f"dash_dom_{dom['id']}", use_container_width=True):
                    st.session_state["prefill_domain_id"] = dom["id"]
                    st.session_state["prefill_topic"] = "All Topics"
                    st.session_state["page"] = "New Interview"
                    st.rerun()
        else:
            for rec in recs:
                with st.container(border=True):
                    st.markdown(f"**{rec['domain_name']} — {rec['weak_topic']}** (`{rec['recommended_difficulty']}`)")
                    st.caption(rec["action_plan"])
                    if st.button(f"Practice {rec['weak_topic']}", key=f"rec_{rec['id']}"):
                        st.session_state["prefill_domain_id"] = rec["domain_id"]
                        st.session_state["prefill_topic"] = rec["weak_topic"]
                        st.session_state["prefill_difficulty"] = rec["recommended_difficulty"]
                        st.session_state["page"] = "New Interview"
                        st.rerun()

    st.subheader("Recent Interview Attempts")
    attempts = dash.get("recent_attempts", [])
    if not attempts:
        st.info("No interview sessions recorded yet.")
    else:
        for att in attempts:
            with st.container(border=True):
                c1, c2, c3, c4, c5 = st.columns([3, 2, 1.5, 1.5, 1.5])
                c1.markdown(f"**{att['domain_name']}** • {att['topic']}")
                c2.caption(f"{att['mode']} • {att['difficulty']}")
                c3.caption(f"{att['answered_count']}/{att['total_questions']} answered")
                c4.markdown(
                    f"**{att['overall_score']}/10**"
                    if att["overall_score"] is not None
                    else f"`{att['status']}`"
                )
                if att["status"] == "completed":
                    if c5.button("View Report", key=f"rep_{att['id']}"):
                        st.session_state["report_session_id"] = att["id"]
                        st.session_state["page"] = "Performance Report"
                        st.rerun()
                else:
                    if c5.button("Resume", key=f"res_{att['id']}"):
                        st.session_state["active_session"] = api_call("GET", f"/interviews/{att['id']}")
                        st.session_state["evaluation"] = st.session_state["active_session"].get("latest_evaluation")
                        st.session_state["hint_count"] = 0
                        st.session_state["question_started_at"] = time.time()
                        st.session_state["session_started_at"] = time.time()
                        st.session_state["page"] = "Interview Room"
                        st.rerun()


def render_new_interview() -> None:
    st.title("Configure Mock Interview Session")
    try:
        domains = api_call("GET", "/domains")
    except Exception as exc:
        st.error(f"Unable to load domains: {exc}")
        return

    if not domains:
        st.warning("No domains found.")
        return

    domain_names = [d["name"] for d in domains]
    default_idx = 0
    prefill_id = st.session_state.get("prefill_domain_id")
    for idx, d in enumerate(domains):
        if d["id"] == prefill_id:
            default_idx = idx
            break

    selected_name = st.selectbox("1. Technical Domain", domain_names, index=default_idx)
    selected_domain = next(d for d in domains if d["name"] == selected_name)

    topic_options = ["All Topics"] + list(selected_domain.get("topics", []))
    prefill_topic = st.session_state.get("prefill_topic", "All Topics")
    topic_idx = topic_options.index(prefill_topic) if prefill_topic in topic_options else 0

    col1, col2, col3 = st.columns(3)
    topic = col1.selectbox("2. Topic Focus", topic_options, index=topic_idx)
    diff_options = ["Beginner", "Intermediate", "Advanced"]
    prefill_diff = st.session_state.get("prefill_difficulty", "Beginner")
    diff_idx = diff_options.index(prefill_diff) if prefill_diff in diff_options else 0
    difficulty = col2.selectbox("3. Difficulty", diff_options, index=diff_idx)
    mode = col3.selectbox("4. Interview Mode", ["Adaptive", "Practice", "Timed"])

    col4, col5, col6 = st.columns(3)
    total_questions = col4.slider("Number of Questions", min_value=1, max_value=10, value=5)
    duration_minutes = col5.select_slider("Duration (Minutes)", options=[5, 10, 15, 20, 30], value=15)

    code_lang = st.session_state.get("selected_language", "Python")
    if is_dsa_domain(selected_domain["name"]):
        code_lang = col6.selectbox(
            "DSA Coding Language",
            CODING_LANGUAGES,
            index=CODING_LANGUAGES.index(code_lang) if code_lang in CODING_LANGUAGES else 0,
        )

    if st.button("Launch Mock Interview", type="primary"):
        try:
            started = api_call(
                "POST",
                "/interviews/start",
                {
                    "domain_id": selected_domain["id"],
                    "topic": topic,
                    "difficulty": difficulty,
                    "total_questions": total_questions,
                    "duration_minutes": duration_minutes,
                    "mode": mode,
                },
            )
            st.session_state["selected_language"] = code_lang
            st.session_state["active_session"] = started
            st.session_state["evaluation"] = None
            st.session_state["hint_count"] = 0
            st.session_state["adaptation_note"] = ""
            st.session_state["question_started_at"] = time.time()
            st.session_state["session_started_at"] = time.time()
            st.session_state["prefill_domain_id"] = None
            st.session_state["prefill_topic"] = "All Topics"
            st.session_state["prefill_difficulty"] = "Beginner"
            st.session_state["page"] = "Interview Room"
            st.rerun()
        except Exception as exc:
            st.error(str(exc))


def render_interview_room() -> None:
    session_data = st.session_state.get("active_session")
    if not session_data:
        st.info("No active interview session. Configure one to begin.")
        return

    session = session_data["session"]
    question = session_data["current_question"]
    q_num = session_data["question_number"]
    evaluation = st.session_state.get("evaluation")

    elapsed_total = int(time.time() - (st.session_state.get("session_started_at") or time.time()))
    remaining_secs = max(0, session["duration_minutes"] * 60 - elapsed_total)
    mins, secs = divmod(remaining_secs, 60)

    top_l, top_r = st.columns([3, 1])
    with top_l:
        st.title(f"{session['domain_name']} — Question {q_num} of {session['total_questions']}")
        st.caption(
            f"Session #{session['id']} • Mode: `{session['mode']}` • "
            f"Difficulty: `{session['current_difficulty']}` • Time Left: `{mins:02d}:{secs:02d}`"
        )
    with top_r:
        st.write("")
        if st.button("End Interview", use_container_width=True):
            api_call("POST", f"/interviews/{session['id']}/end")
            st.session_state["report_session_id"] = session["id"]
            st.session_state["active_session"] = None
            st.session_state["evaluation"] = None
            st.session_state["page"] = "Performance Report"
            st.rerun()

    st.progress(min(1.0, q_num / max(1, session["total_questions"])))

    if st.session_state.get("adaptation_note"):
        st.info(f"Adaptive Engine: {st.session_state['adaptation_note']}")

    left, right = st.columns([3, 2])
    with left:
        with st.container(border=True):
            st.markdown(f"**Topic:** `{question['topic']}` • **Difficulty:** `{question['difficulty']}`")
            st.markdown(question["question_text"])

            hints = question.get("hints", [])
            hint_count = st.session_state.get("hint_count", 0)
            if hints:
                if hint_count < len(hints) and not evaluation:
                    if st.button(f"💡 Show Hint ({hint_count}/{len(hints)})"):
                        st.session_state["hint_count"] = hint_count + 1
                        st.rerun()
                for idx in range(hint_count):
                    st.warning(f"**Hint {idx + 1}:** {hints[idx]}")

        dsa_default = is_dsa_domain(session["domain_name"])
        mode_choice = st.radio(
            "Workspace Mode",
            ["Code Editor", "Written Notes"],
            index=0 if dsa_default else 1,
            horizontal=True,
            disabled=bool(evaluation),
        )
        code_mode = mode_choice == "Code Editor"

        editor_key = f"answer_q_{session['id']}_{question['id']}"
        lang_key = f"lang_q_{session['id']}_{question['id']}"

        c_lang, c_eval = st.columns(2)
        selected_lang = st.session_state.get("selected_language", "Python")
        if code_mode:
            selected_lang = c_lang.selectbox(
                "Programming Language",
                CODING_LANGUAGES,
                index=CODING_LANGUAGES.index(selected_lang) if selected_lang in CODING_LANGUAGES else 0,
                key=lang_key,
                disabled=bool(evaluation),
            )
            if selected_lang != st.session_state.get("selected_language"):
                st.session_state["selected_language"] = selected_lang
                current_val = st.session_state.get(editor_key, "").strip()
                if not current_val or any(t.strip() == current_val for t in LANGUAGE_TEMPLATES.values()):
                    st.session_state[editor_key] = LANGUAGE_TEMPLATES[selected_lang]

            if editor_key not in st.session_state:
                st.session_state[editor_key] = LANGUAGE_TEMPLATES[selected_lang]

        eval_choice = c_eval.selectbox(
            "Evaluation Engine",
            ["Auto (AI + Rule Fallback)", "Rule-Based Engine"],
            disabled=bool(evaluation),
        )
        eval_mode = "rule_based" if eval_choice == "Rule-Based Engine" else "auto"

        answer_text = st.text_area(
            f"{'Code Solution (' + selected_lang + ')' if code_mode else 'Your Answer'}",
            key=editor_key,
            height=280,
            disabled=bool(evaluation),
            placeholder="Write your code or technical explanation here...",
        )

        if not evaluation:
            if st.button("Submit Answer", type="primary"):
                cleaned = (answer_text or "").strip()
                if not cleaned or (code_mode and any(t.strip() == cleaned for t in LANGUAGE_TEMPLATES.values())):
                    st.error("Please write your solution before submitting.")
                else:
                    time_taken = int(time.time() - (st.session_state.get("question_started_at") or time.time()))
                    try:
                        res = api_call(
                            "POST",
                            f"/interviews/{session['id']}/submit-answer",
                            {
                                "question_id": question["id"],
                                "answer_text": answer_text,
                                "hints_used": st.session_state.get("hint_count", 0),
                                "time_taken_seconds": max(1, time_taken),
                                "evaluation_mode": eval_mode,
                                "programming_language": selected_lang if code_mode else None,
                            },
                        )
                        st.session_state["evaluation"] = res
                        st.rerun()
                    except Exception as exc:
                        st.error(str(exc))
        else:
            if evaluation["has_more_questions"]:
                if st.button("Next Question →", type="primary"):
                    try:
                        nxt = api_call("POST", f"/interviews/{session['id']}/next-question")
                        st.session_state["active_session"] = {
                            "session": nxt["session"],
                            "current_question": nxt["current_question"],
                            "question_number": nxt["question_number"],
                        }
                        st.session_state["adaptation_note"] = nxt.get("adaptation_note", "")
                        st.session_state["evaluation"] = None
                        st.session_state["hint_count"] = 0
                        st.session_state["question_started_at"] = time.time()
                        st.rerun()
                    except Exception as exc:
                        st.error(str(exc))
            else:
                if st.button("Finish & View Report", type="primary"):
                    api_call("POST", f"/interviews/{session['id']}/end")
                    st.session_state["report_session_id"] = session["id"]
                    st.session_state["active_session"] = None
                    st.session_state["evaluation"] = None
                    st.session_state["page"] = "Performance Report"
                    st.rerun()

    with right:
        st.subheader("Evaluation & Feedback")
        if not evaluation:
            st.info("Submit your answer to view your score, strengths, weaknesses, and improved solution.")
        else:
            m1, m2, m3 = st.columns(3)
            m1.metric("Overall", f"{evaluation['score']}/10")
            m2.metric("Correctness", evaluation["correctness"])
            m3.metric("Completeness", evaluation["completeness"])
            st.caption(f"Method: `{evaluation['evaluation_method']}`")

            if evaluation.get("adaptive_preview"):
                st.info(f"Next step: {evaluation['adaptive_preview']}")

            st.markdown("**Strengths**")
            for s in evaluation.get("strengths", []):
                st.markdown(f"- {s}")

            st.markdown("**Weaknesses**")
            for w in evaluation.get("weaknesses", []):
                st.markdown(f"- {w}")

            if evaluation.get("missing_concepts"):
                st.markdown("**Missing Concepts**")
                st.write(", ".join(evaluation["missing_concepts"]))

            st.markdown("**Suggested Improved Solution**")
            st.code(evaluation.get("suggested_answer", ""))


def render_report() -> None:
    session_id = st.session_state.get("report_session_id")
    if not session_id:
        st.info("Select a completed session from Dashboard or History to view its report.")
        return

    try:
        report = api_call("GET", f"/performance/report/{session_id}")
    except Exception as exc:
        st.error(f"Could not load report: {exc}")
        return

    session = report["session"]
    st.title(f"Performance Report — {session['domain_name']}")
    st.caption(f"Session #{session['id']} • Mode: `{session['mode']}` • Difficulty: `{session['difficulty']}`")

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Overall Score", f"{report['overall_score']}/10")
    m2.metric("Avg Correctness", f"{report['average_correctness']}/10")
    m3.metric("Avg Completeness", f"{report['average_completeness']}/10")
    m4.metric("Domain Average", f"{report['domain_average_score']}/10")

    results = report.get("question_results", [])
    if results:
        rows = []
        for item in results:
            rows.append(
                {
                    "Question": f"Q{item['question_order']}",
                    "Score": item["score"],
                    "Correctness": item["correctness"],
                    "Completeness": item["completeness"],
                }
            )
        df = pd.DataFrame(rows).melt("Question", var_name="Metric", value_name="Value")
        chart = (
            alt.Chart(df)
            .mark_bar(cornerRadiusTopLeft=4, cornerRadiusTopRight=4)
            .encode(
                x="Question:N",
                y=alt.Y("Value:Q", scale=alt.Scale(domain=[0, 10])),
                color="Metric:N",
                xOffset="Metric:N",
                tooltip=["Question", "Metric", "Value"],
            )
            .properties(height=280)
        )
        st.altair_chart(chart, use_container_width=True)

    c_left, c_right = st.columns(2)
    with c_left:
        st.subheader("Topic Diagnostics")
        st.markdown("**Strong Topics:** " + (", ".join(report["strong_topics"]) or "None yet"))
        st.markdown("**Weak Topics:** " + (", ".join(report["weak_topics"]) or "None flagged"))
    with c_right:
        st.subheader("Improvement Plan & Next Step")
        for tip in report.get("improvement_suggestions", []):
            st.markdown(f"- {tip}")
        next_rec = report.get("recommended_next_session", {})
        if next_rec and st.button("Practice Recommended Session", type="primary"):
            st.session_state["prefill_domain_id"] = next_rec.get("domain_id")
            st.session_state["prefill_topic"] = next_rec.get("topic", "All Topics")
            st.session_state["prefill_difficulty"] = next_rec.get("difficulty", "Beginner")
            st.session_state["page"] = "New Interview"
            st.rerun()

    st.subheader("Question-by-Question Review")
    for item in results:
        with st.expander(f"Q{item['question_order']} • {item['topic']} ({item['difficulty']}) — Score: {item['score']}/10", expanded=True):
            st.markdown(item["question_text"])
            col_a, col_b = st.columns(2)
            with col_a:
                st.caption("Your Submission")
                st.code(item["answer_text"] or "(Empty)")
            with col_b:
                st.caption("Suggested Improved Solution")
                st.code(item["suggested_answer"])


def render_history() -> None:
    st.title("Interview History & Score Progression")
    try:
        items = api_call("GET", "/interviews/history")
    except Exception as exc:
        st.error(f"Failed to load history: {exc}")
        return

    if not items:
        st.info("No interview sessions recorded yet.")
        return

    domains = ["All Domains"] + sorted({item["domain_name"] for item in items})
    chosen_domain = st.selectbox("Filter by Domain", domains)
    filtered = items if chosen_domain == "All Domains" else [i for i in items if i["domain_name"] == chosen_domain]

    completed = [i for i in reversed(filtered) if i["status"] == "completed" and i["overall_score"] is not None]
    if completed:
        df = pd.DataFrame(
            [{"Attempt": f"#{i['id']}", "Score": i["overall_score"], "Domain": i["domain_name"]} for i in completed]
        )
        chart = (
            alt.Chart(df)
            .mark_line(point=True, color="#38BDF8")
            .encode(
                x=alt.X("Attempt:N", sort=None),
                y=alt.Y("Score:Q", scale=alt.Scale(domain=[0, 10])),
                tooltip=["Attempt", "Domain", "Score"],
            )
            .properties(height=240)
        )
        st.altair_chart(chart, use_container_width=True)

    for item in filtered:
        with st.container(border=True):
            c1, c2, c3, c4, c5 = st.columns([3, 2, 1.5, 1.5, 1.5])
            c1.markdown(f"**#{item['id']} • {item['domain_name']}** ({item['topic']})")
            c2.caption(f"{item['mode']} • {item['difficulty']}")
            c3.caption(f"{item['answered_count']}/{item['total_questions']} answered")
            c4.markdown(f"**{item['overall_score']}/10**" if item["overall_score"] is not None else f"`{item['status']}`")
            if item["status"] == "completed":
                if c5.button("Report", key=f"hist_rep_{item['id']}"):
                    st.session_state["report_session_id"] = item["id"]
                    st.session_state["page"] = "Performance Report"
                    st.rerun()
            else:
                if c5.button("Resume", key=f"hist_res_{item['id']}"):
                    st.session_state["active_session"] = api_call("GET", f"/interviews/{item['id']}")
                    st.session_state["evaluation"] = st.session_state["active_session"].get("latest_evaluation")
                    st.session_state["hint_count"] = 0
                    st.session_state["question_started_at"] = time.time()
                    st.session_state["session_started_at"] = time.time()
                    st.session_state["page"] = "Interview Room"
                    st.rerun()


def main() -> None:
    init_state()
    ensure_backend_running()

    health_data = None
    try:
        health_data = api_call("GET", "/health")
    except Exception:
        health_data = None

    sync_profile()
    render_sidebar(health_data)

    page = st.session_state.get("page", "Home")
    if not st.session_state.get("token"):
        if page == "Sign In":
            render_login()
        elif page == "Register":
            render_register()
        else:
            render_home()
        return

    if page == "Dashboard":
        render_dashboard()
    elif page == "New Interview":
        render_new_interview()
    elif page == "Interview Room":
        render_interview_room()
    elif page == "Performance Report":
        render_report()
    elif page == "History":
        render_history()
    else:
        render_dashboard()


if __name__ == "__main__":
    main()
