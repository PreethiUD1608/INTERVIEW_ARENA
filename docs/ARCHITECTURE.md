# System Architecture — InterviewArena

**Project:** InterviewArena – Interactive Mock Interview Simulator  
**Author:** Preethi U D (USN: `1TE25CS209`, Roll No: `28`)

---

## 1. High-Level Architecture

InterviewArena uses a clean three-tier client–server architecture with strict separation between the React presentation layer, the FastAPI business/AI orchestration layer, and the Supabase PostgreSQL data layer.

```mermaid
flowchart LR
    User["Student Browser (React + Tailwind + Recharts)"]
    API["FastAPI REST API (Python)"]
    Auth["Auth & Security (PyJWT + bcrypt)"]
    Eval["Evaluation Service (Rule Engine + LLM JSON)"]
    Adapt["Adaptive Engine & Roadmap Service"]
    DB[("Supabase PostgreSQL (SQLAlchemy + Alembic)")]
    LLM["External LLM API (OpenAI / Gemini)"]

    User -->|"HTTPS / JSON + Bearer JWT"| API
    API --> Auth
    API --> Eval
    API --> Adapt
    Auth --> DB
    Eval --> DB
    Adapt --> DB
    Eval -->|"Backend-only API Key"| LLM
```

---

## 2. Directory & Module Structure

```text
interview_arena/
├── .env.example                      # Unified reference for environment variables
├── .gitignore
├── README.md
├── docs/
│   ├── PROJECT_DESCRIPTION.md
│   ├── ARCHITECTURE.md
│   └── PROCEDURE.md
├── backend/
│   ├── alembic.ini                   # Alembic migration configuration
│   ├── alembic/
│   │   ├── env.py                    # Wired to app.core.config & app.db.base
│   │   └── versions/                 # Database migration scripts
│   ├── requirements.txt
│   ├── .env.example
│   ├── app/
│   │   ├── main.py                   # FastAPI entrypoint, CORS, router mounting
│   │   ├── core/
│   │   │   ├── config.py             # Pydantic BaseSettings (.env loading)
│   │   │   └── security.py           # bcrypt hashing & JWT encode/decode (Phase 3)
│   │   ├── db/
│   │   │   ├── base.py               # SQLAlchemy DeclarativeBase
│   │   │   └── session.py            # Engine, SessionLocal, get_db, health probe
│   │   ├── models/                   # SQLAlchemy ORM models (7 tables)
│   │   ├── schemas/                  # Pydantic v2 request/response DTOs
│   │   ├── api/
│   │   │   ├── deps.py               # DB & authenticated student dependencies
│   │   │   └── routes/
│   │   │       ├── health.py         # GET /api/health
│   │   │       ├── auth.py           # /auth/register, /auth/login
│   │   │       ├── students.py       # /students/profile
│   │   │       ├── domains.py        # /domains, /questions
│   │   │       ├── interviews.py     # /interviews/* lifecycle
│   │   │       └── performance.py    # /performance/dashboard, /report/{id}
│   │   ├── services/
│   │   │   ├── rule_evaluator.py     # Deterministic keyword/component scorer
│   │   │   ├── ai_evaluator.py       # Structured JSON LLM evaluation + fallback
│   │   │   ├── question_service.py   # Bank selection + optional AI generation
│   │   │   ├── adaptive_engine.py    # Score-based difficulty & topic selection
│   │   │   └── roadmap_service.py    # Weak topic detection & study roadmap
│   │   └── seed/                     # Initial domains and question bank seeder
│   └── tests/                        # Pytest unit & integration tests
└── frontend/
    ├── index.html
    ├── package.json
    ├── vite.config.js                # Proxies /api -> http://127.0.0.1:8000
    ├── tailwind.config.js
    ├── postcss.config.js
    ├── .env.example
    └── src/
        ├── main.jsx
        ├── index.css
        ├── App.jsx                   # React Router routes & protected guards
        ├── api/
        │   └── client.js             # Central HTTP client with JWT header injection
        ├── context/                  # AuthContext (student session & token state)
        ├── components/               # Reusable UI (Navbar, Hero, Features, Charts, Timer)
        └── pages/                    # Landing, Login, Register, Dashboard, Config, Room, Report, History
```

---

## 3. Database Schema & Relationships (PostgreSQL)

The relational schema consists of **7 core tables** managed with SQLAlchemy ORM and Alembic migrations:

```mermaid
erDiagram
    STUDENTS ||--o{ INTERVIEW_SESSIONS : starts
    STUDENTS ||--o{ PERFORMANCE : tracks
    STUDENTS ||--o{ LEARNING_RECOMMENDATIONS : receives
    DOMAINS ||--o{ QUESTIONS : contains
    DOMAINS ||--o{ INTERVIEW_SESSIONS : scopes
    DOMAINS ||--o{ PERFORMANCE : aggregates
    DOMAINS ||--o{ LEARNING_RECOMMENDATIONS : targets
    INTERVIEW_SESSIONS ||--o{ STUDENT_ANSWERS : records
    QUESTIONS ||--o{ STUDENT_ANSWERS : evaluated_in

    STUDENTS {
        int id PK
        string name
        string email UK
        string usn
        string roll_number
        string password_hash
        datetime created_at
    }
    DOMAINS {
        int id PK
        string name UK
        string slug UK
        text description
    }
    QUESTIONS {
        int id PK
        int domain_id FK
        string topic
        string difficulty
        text question_text
        json expected_keywords
        json expected_components
        json hints
        text sample_answer
        string source
    }
    INTERVIEW_SESSIONS {
        int id PK
        int student_id FK
        int domain_id FK
        string topic
        string difficulty
        string mode
        int total_questions
        int duration_minutes
        string status
        float overall_score
        datetime started_at
        datetime ended_at
    }
    STUDENT_ANSWERS {
        int id PK
        int session_id FK
        int question_id FK
        int question_order
        text answer_text
        int hints_used
        int time_taken_seconds
        float score
        float correctness
        float completeness
        json strengths
        json weaknesses
        json missing_concepts
        text suggested_answer
        string evaluation_method
    }
    PERFORMANCE {
        int id PK
        int student_id FK
        int domain_id FK
        string topic
        int attempts_count
        float average_score
        boolean is_weak_topic
        datetime updated_at
    }
    LEARNING_RECOMMENDATIONS {
        int id PK
        int student_id FK
        int domain_id FK
        string weak_topic
        json recommended_topics
        string recommended_difficulty
        text action_plan
        datetime created_at
    }
```

### Relationship Summary
- **One-to-Many (`students` → `interview_sessions`):** A student can take many mock interviews; each session belongs to one student.
- **One-to-Many (`domains` → `questions`):** Each technical domain contains multiple categorized questions.
- **One-to-Many (`interview_sessions` → `student_answers`):** A session records ordered answers for every attempted question.
- **Many-to-One (`student_answers` → `questions`):** Links each student submission back to the exact prompt and evaluation rubric.
- **Composite Analytics (`performance` & `learning_recommendations`):** Continuously updated per `(student_id, domain_id, topic)` when sessions complete.

---

## 4. Backend REST API Design

| Endpoint | Method | Auth | Purpose |
|---|---|---|---|
| `/api/health` | `GET` | Public | Verify FastAPI service and Supabase PostgreSQL connectivity (implemented in Phase 1) |
| `/auth/register` | `POST` | Public | Register a new student account with hashed password |
| `/auth/login` | `POST` | Public | Authenticate student and issue JWT access token |
| `/students/profile` | `GET` | JWT | Retrieve authenticated student profile details |
| `/domains` | `GET` | Public/JWT | List supported technical domains and available topics |
| `/questions` | `GET` | JWT | Query seeded/stored questions filtered by domain, topic, difficulty |
| `/interviews/start` | `POST` | JWT | Create a new interview session and return the first question |
| `/interviews/{id}/submit-answer` | `POST` | JWT | Persist answer and return rule/AI evaluation JSON |
| `/interviews/{id}/next-question` | `POST` | JWT | Select next non-repeating question (adaptive if `Adaptive` mode) |
| `/interviews/{id}/end` | `POST` | JWT | Finalize session, calculate aggregate scores, update `performance` & `learning_recommendations` |
| `/interviews/history` | `GET` | JWT | Return past interview sessions with score, domain, difficulty, and date |
| `/performance/dashboard` | `GET` | JWT | Return dashboard KPIs, domain averages, recent attempts, and recommendations |
| `/performance/report/{id}` | `GET` | JWT | Return detailed question-by-question report for a specific session |

---

## 5. Dual Evaluation & Adaptive Flow

1. **Rule-Based Evaluation (Deterministic Core):**
   - Normalizes answer text, checks coverage against `expected_keywords` and `expected_components`, applies a small penalty if progressive hints were revealed, and produces structured JSON (`score`, `correctness`, `completeness`, `strengths`, `weaknesses`, `missing_concepts`, `suggested_answer`).
2. **AI-Based Evaluation (Enhanced Layer):**
   - Invoked securely on the FastAPI server using `OPENAI_API_KEY` or `GEMINI_API_KEY` from `backend/.env`.
   - Requests strict JSON output matching the same schema. If the external API key is unset, rate-limited, or unavailable, the service gracefully falls back to the rule-based evaluator.
3. **Adaptive Question Selection:**
   - Evaluates the latest answer score:
     - `8–10`: Step up difficulty (`Beginner → Intermediate → Advanced`).
     - `5–7`: Maintain current difficulty.
     - `0–4`: Step down difficulty (`Advanced → Intermediate → Beginner`) or prioritize weak topics in the same domain.
   - Excludes `question_id` values already asked in the current `interview_sessions` record.

---

## 6. Security & Deployment Architecture

- **Password Security:** Passwords are salted and hashed with `bcrypt` before storing in PostgreSQL; plaintext passwords are never persisted or logged.
- **Stateless Auth:** FastAPI verifies `Authorization: Bearer <token>` JWT signatures via `JWT_SECRET_KEY`.
- **Secret Isolation:** API keys (`OPENAI_API_KEY`, `GEMINI_API_KEY`, `DATABASE_URL`, `JWT_SECRET_KEY`) reside strictly in backend environment variables and are excluded from Git via `.gitignore`.
- **Production Topology:**
  - **Frontend:** Hosted on **Vercel** (`VITE_API_BASE_URL` pointing to Render backend URL).
  - **Backend:** Hosted on **Render** (`uvicorn app.main:app --host 0.0.0.0 --port $PORT`).
  - **Database:** Managed **Supabase PostgreSQL** (`?sslmode=require`).
