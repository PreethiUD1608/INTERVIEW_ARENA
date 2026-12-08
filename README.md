# InterviewArena – Interactive Mock Interview Simulator

**Student:** Preethi U D (USN: `1TE25CS209`, Roll No: `28`)  
**Project Type:** Skill Lab Project

## Project Documentation
- [Project Description](docs/PROJECT_DESCRIPTION.md) — Problem statement, objectives, features, and tech stack
- [System Architecture](docs/ARCHITECTURE.md) — System design, folder layout, 7-table ER diagram, and API contract
- [Development & Run Procedure](docs/PROCEDURE.md) — Step-by-step setup, Supabase configuration, commands, and phase checklist

## Tech Stack
- **Frontend:** React.js (Vite), HTML5, CSS3, Tailwind CSS, JavaScript, Recharts
- **Backend:** Python 3.13, FastAPI, SQLAlchemy, Alembic, PyJWT, bcrypt
- **Database:** PostgreSQL
- **AI Integration:** OpenAI / Google Gemini API (structured JSON responses, backend-only)

## Project Structure
```text
interview_arena/
├── .env.example
├── .gitignore
├── README.md
├── backend/
│   ├── alembic/
│   ├── alembic.ini
│   ├── requirements.txt
│   ├── .env.example
│   ├── app/
│   │   ├── main.py
│   │   ├── core/config.py
│   │   ├── db/{base.py,session.py}
│   │   ├── api/routes/health.py
│   │   ├── models/
│   │   ├── schemas/
│   │   ├── services/
│   │   └── seed/
│   └── tests/test_health.py
└── frontend/
    ├── index.html
    ├── package.json
    ├── vite.config.js
    ├── tailwind.config.js
    ├── postcss.config.js
    ├── .env.example
    └── src/
        ├── App.jsx
        ├── main.jsx
        ├── index.css
        ├── api/client.js
        ├── components/
        ├── pages/
        └── context/
```

## How to Run (Windows PowerShell)

### 1. Configure Environment Variables
Copy `.env.example` to `.env` inside `backend/` and `frontend/` (already scaffolded for local development):
- Update `backend/.env` with your PostgreSQL `DATABASE_URL` and a strong `JWT_SECRET_KEY`.

### 2. Run the Backend (FastAPI)
```powershell
cd backend
python -m pip install -r requirements.txt
python -m pytest -v
python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```
- API Docs: `http://127.0.0.1:8000/docs`
- Health Check: `http://127.0.0.1:8000/api/health`

### 3. Run the Frontend (React + Vite)
> Note: On Windows systems where PowerShell blocks `npm.ps1`, use `npm.cmd`.
```powershell
cd frontend
npm.cmd install
npm.cmd run dev
```
- Frontend URL: `http://localhost:5173`
