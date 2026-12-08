# Development & Execution Procedure — InterviewArena

**Project:** InterviewArena – Interactive Mock Interview Simulator  
**Student:** Preethi U D (USN: `1TE25CS209`, Roll No: `28`)  
**Environment:** Windows PowerShell

---

## 1. Prerequisites

Ensure the following tools and accounts are available:
- **Python 3.11+** (verified workspace runtime: `Python 3.13.7`)
- **Node.js 20+ & npm** (verified workspace runtime: `Node v24.19.0`, `npm 11.17.0`)
  > **Windows Note:** If PowerShell blocks `npm.ps1` due to execution policy, use `npm.cmd` for all npm commands.
- **Supabase Account** (free PostgreSQL database)
- *(Optional for Phase 6/8 AI features)* OpenAI or Google Gemini API key

---

## 2. Initial Setup Procedure

### Step 1: Configure Backend Environment (`backend/.env`)
1. Open [backend/.env.example](file:///../backend/.env.example) as reference and update [backend/.env](file:///../backend/.env).
2. In your **Supabase Dashboard** → **Project Settings** → **Database** → **Connection string (URI)**, copy the PostgreSQL URI and format it for SQLAlchemy + `psycopg2`:
   ```env
   DATABASE_URL=postgresql+psycopg2://postgres:YOUR_PASSWORD@db.YOUR_PROJECT_REF.supabase.co:5432/postgres?sslmode=require
   JWT_SECRET_KEY=replace-with-a-long-random-secret
   CORS_ORIGINS=http://localhost:5173,http://127.0.0.1:5173
   ```
3. *(Optional)* Add `OPENAI_API_KEY` or `GEMINI_API_KEY` for AI question generation and AI answer evaluation.

### Step 2: Install Backend Dependencies
```powershell
cd "c:\Users\Preethi U D\OneDrive\Desktop\interview_arena\backend"
python -m pip install -r requirements.txt
```

### Step 3: Install Frontend Dependencies
```powershell
cd "c:\Users\Preethi U D\OneDrive\Desktop\interview_arena\frontend"
npm.cmd install
```

---

## 3. Running the Application Locally

Open **two separate PowerShell terminals**:

### Terminal 1 — FastAPI Backend
```powershell
cd "c:\Users\Preethi U D\OneDrive\Desktop\interview_arena\backend"
python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```
Verify:
- Root endpoint: `http://127.0.0.1:8000/`
- Health check: `http://127.0.0.1:8000/api/health`
- Interactive Swagger docs: `http://127.0.0.1:8000/docs`

### Terminal 2 — React + Vite Frontend
```powershell
cd "c:\Users\Preethi U D\OneDrive\Desktop\interview_arena\frontend"
npm.cmd run dev
```
Verify:
- Open `http://localhost:5173` in a browser.
- Confirm the navbar status badge reflects live `/api/health` connectivity.

---

## 4. Database Migration & Seeding Procedure (Phase 3+)

Once `DATABASE_URL` in `backend/.env` points to your Supabase PostgreSQL instance and ORM models are added in Phase 3+:

```powershell
cd "c:\Users\Preethi U D\OneDrive\Desktop\interview_arena\backend"

# Generate a new migration after model changes
python -m alembic revision --autogenerate -m "describe_migration"

# Apply migrations to Supabase PostgreSQL
python -m alembic upgrade head
```

---

## 5. Verification & Testing Procedure

Run these checks after completing each development phase:

### Backend Automated Tests
```powershell
cd "c:\Users\Preethi U D\OneDrive\Desktop\interview_arena\backend"
python -m pytest -v
```

### Frontend Production Build Check
```powershell
cd "c:\Users\Preethi U D\OneDrive\Desktop\interview_arena\frontend"
npm.cmd run build
```

---

## 6. Phase-by-Phase Development Procedure

| Phase | Module | Status | Verification Gate |
|---|---|---|---|
| **Phase 1** | Project setup, FastAPI + React/Tailwind skeleton, Alembic, `/api/health` | **Completed** | `pytest -v` (5 passed), `npm.cmd run build` passed |
| **Phase 2** | Landing Page UI/UX (Navbar, Hero preview, Features, Workflow, Domains, Footer) | **Completed** | `npm.cmd run build` (1590 modules), `pytest -v` (5 passed) |
| **Phase 3** | Auth (`students` table, `bcrypt`, JWT `/auth/register`, `/auth/login`, `/students/profile`, Login/Register UI) | **Next** | Register/login API tests + Supabase migration + UI route guard test |
| **Phase 4** | Student Dashboard (profile, completed count, avg score, domain stats, recommendations) | Pending | Dashboard API & Recharts UI check |
| **Phase 5** | Interview Configuration (domain, topic, difficulty, count, duration, mode) | Pending | Config form validation & session creation |
| **Phase 6** | Question Bank Seeder + AI Question Generation | Pending | Seeder idempotency + non-repeating query tests |
| **Phase 7** | Interview Room (editor, timer, progress, hints, persistence) | Pending | Timer, hint reveal, and DB answer persistence tests |
| **Phase 8** | Dual Answer Evaluation (8A Rule-based first, 8B AI JSON + fallback) | Pending | Unit tests for scoring rubric + live LLM JSON check |
| **Phase 9** | Adaptive Interview Engine (`8–10` up, `5–7` same, `0–4` down/reinforce) | Pending | Adaptive transition unit & session tests |
| **Phase 10–12** | Performance Reports, Weak Topic Detection, Learning Roadmap, History | Pending | End-to-end report accuracy & history replay checks |
| **Phase 13–14** | Full Integration Testing & Deployment (Vercel + Render + Supabase) | Pending | Full test suite + deployed smoke tests |

---

## 7. Common Troubleshooting (Windows)

- **`npm.ps1 cannot be loaded because running scripts is disabled`:** Run `npm.cmd` instead of `npm` in PowerShell.
- **Supabase SSL connection error:** Ensure `?sslmode=require` is appended to `DATABASE_URL` in `backend/.env`.
- **CORS error in browser:** Ensure `http://localhost:5173` and `http://127.0.0.1:5173` are listed in `CORS_ORIGINS` in `backend/.env`.
- **Port 8000 or 5173 already in use:** Stop the older terminal process or pass `--port 8001` (and update `VITE_API_BASE_URL`).
