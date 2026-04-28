# Virtual AI Office MVP

A local single-owner virtual office where AI employees discuss company plans in a group chat. The MVP uses FastAPI, React, CrewAI-ready modular department services, and a PostgreSQL/pgvector-oriented data model.

## Backend

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e .[test]
uvicorn app.main:app --reload
```

## Frontend

```powershell
cd frontend
npm install
npm run dev
```

Open `http://localhost:5173`.

## Notes

- The current MVP ships with an in-memory store so the app runs immediately.
- The backend model and API are shaped for PostgreSQL + pgvector persistence in the next iteration.
- Each agent stores its own OpenAI-compatible endpoint/model configuration server-side.
