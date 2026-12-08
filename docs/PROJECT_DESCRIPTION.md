# Project Description — InterviewArena

**Project Title:** InterviewArena – Interactive Mock Interview Simulator  
**Student Name:** Preethi U D  
**USN:** 1TE25CS209  
**Roll Number:** 28  
**Project Type:** Skill Lab Project  

---

## 1. Problem Statement

Engineering students preparing for technical placements often rely on static question lists or passive reading. Traditional practice platforms rarely evaluate open-ended conceptual explanations, do not simulate real-time interview pressure, and do not adapt question difficulty or generate personalized remediation plans based on a student's recurring mistakes.

**InterviewArena** addresses this gap by providing an interactive, full-stack mock interview simulator that generates domain-specific technical questions, evaluates student responses through both deterministic rule-based criteria and structured AI feedback, adapts difficulty dynamically, and converts historical performance into a personalized learning roadmap.

---

## 2. Project Objectives

- Generate technical interview questions categorized by domain, topic, and difficulty level (`Beginner`, `Intermediate`, `Advanced`).
- Provide a dedicated, distraction-free Interview Room where students can write structured answers under timed or practice conditions.
- Evaluate answers consistently using a dual approach:
  - **Rule-based evaluation** (keyword coverage and expected answer components) so core evaluation always works reliably offline or without API quota.
  - **AI-based evaluation** (LLM structured JSON analysis) for deeper conceptual assessment, missing concepts, and suggested improved answers.
- Provide actionable feedback including score out of 10, correctness, completeness, strengths, weaknesses, and improvement suggestions.
- Dynamically adjust subsequent question difficulty based on student performance.
- Identify weak topics across sessions and build a personalized learning roadmap.
- Maintain complete interview history so students can revisit past sessions and track progress over time.

---

## 3. Core & Unique Features

1. **Adaptive Interview Engine**  
   Adjusts the next question's difficulty using the previous answer's score:
   - `8–10`: Increase difficulty
   - `5–7`: Maintain difficulty
   - `0–4`: Reduce difficulty or reinforce fundamentals
   Prevents duplicate questions within a session while staying aligned with the selected domain.

2. **Interview Pressure Mode**  
   Supports configurable countdown timers per session to simulate realistic technical screening rounds, alongside an untimed Practice mode.

3. **Smart Hint System**  
   Offers progressive, layered hints during an active interview to help students reason toward the solution without revealing the full answer immediately.

4. **Weak Topic Detection**  
   Aggregates topic-wise scores in PostgreSQL to flag recurring weak concepts where the student consistently underperforms.

5. **Personalized Learning Roadmap**  
   Recommends foundational topics and practice sessions before advancing to harder concepts (for example, recommending array operations, searching, and sorting if a student struggles in DSA arrays).

6. **Interview Performance Analysis**  
   Generates post-interview reports and dashboard analytics visualizing correctness, completeness, domain-wise averages, and score trends via Recharts.

7. **Interview History & Replay**  
   Persists completed sessions with timestamps, domain, difficulty, overall score, submitted answers, and detailed feedback for retrospective review.

---

## 4. Supported Technical Domains

- **Data Structures & Algorithms (DSA):** Arrays & Hashing, Trees & Graphs, Dynamic Programming, Sorting & Searching
- **Python & FastAPI Backend:** REST APIs, Async I/O, JWT Authentication, Dependency Injection
- **Databases & SQL (PostgreSQL):** Normalization, Joins & Aggregations, Indexing, ACID Transactions
- **Operating Systems:** Processes & Threads, Deadlocks, CPU Scheduling, Virtual Memory
- **Computer Networks:** TCP/UDP, HTTP/HTTPS & TLS, DNS Resolution, Load Balancing
- **OOP & System Design:** SOLID Principles, Caching Strategies, Rate Limiting, Scalable APIs

---

## 5. Technology Stack

| Layer | Technologies | Purpose |
|---|---|---|
| **Frontend** | React.js (Vite), HTML5, CSS3, Tailwind CSS, JavaScript, React Router, Recharts, Lucide Icons | Responsive developer-oriented UI, Interview Room workspace, and performance charts |
| **Backend** | Python 3.13, FastAPI, Pydantic, Uvicorn | High-performance REST APIs, validation, evaluation engines, and adaptive selection |
| **Database** | PostgreSQL (Supabase), SQLAlchemy, Alembic | Relational persistence for students, questions, sessions, answers, performance, and roadmaps |
| **Authentication** | PyJWT, bcrypt | Secure password hashing and stateless JWT route protection |
| **AI Integration** | OpenAI / Google Gemini API (backend-only) | Dynamic question generation and structured JSON answer evaluation |
| **Deployment** | Vercel (Frontend), Render (Backend), Supabase (PostgreSQL) | Cloud hosting with isolated environment secrets |

---

## 6. Priority & Execution Strategy

To ensure a reliable, testable application at every milestone, development follows a **core-first incremental strategy**:
1. **Essential Core First:** Landing page, student authentication, dashboard, session configuration, seeded question bank, Interview Room, rule-based evaluation, performance reports, and interview history.
2. **High-Priority Intelligence Next:** Backend LLM integration (structured JSON) with automatic fallback to rule-based scoring, followed by the Adaptive Interview Engine.
3. **Advanced Personalization & Release:** Weak-topic detection, personalized learning roadmap, full automated/manual testing, and cloud deployment.
