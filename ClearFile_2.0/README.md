# ClearFile 2.0 — React + FastAPI + SQLite

Evidence-aware financial document review platform. This version replaces the Streamlit interface with a React website and uses a local SQLite database for applications, workflow checkpoints and background jobs. The existing Python extraction, consistency, anomaly and supervisor-worker modules are retained.

## 1. Requirements
- Python 3.10+
- Node.js 20+ and npm
- Tesseract OCR only if scanned images need OCR

No MySQL installation is needed. SQLite is included with Python and the database file is created automatically.

## 2. Configure environment
Copy `.env.example` to `.env` in the project root. Add your Gemini API key only if you want to use the optional chat assistant. The application database is created automatically at `data/clearfile.db`.

Never upload `.env` or real applicant documents to GitHub. Use fictional data for demonstrations.

## 3. Start backend (PowerShell, project root)
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn backend.main:app --reload --port 8000
```
API docs: http://localhost:8000/docs

## 4. Start frontend (second PowerShell, project root)
```powershell
cd frontend
npm install
npm run dev
```
Open http://localhost:5173

## Features
- React dashboard and application register
- Multi-document upload (PDF/TXT/PNG/JPG)
- Existing Python extraction, comparison, anomaly and memo logic
- Evidence traceability by source document and field value
- Human review status and notes
- Supervisor-worker workflow endpoint and SQLite checkpoints
- SQLite-backed application records and background job queue
- CSV export and optional Gemini assistant

## Implementation notes and limitations
- Verification workers use deterministic Python logic; Gemini is only used by the optional conversational assistant.
- Extraction is pattern-based and depends on readable text/layout; it is not a trained ML model. Scanned-image OCR needs Tesseract.
- SQLite is appropriate for a local prototype and single-machine demonstration. It supports multiple connections, but writes are serialized; use a server database for heavier concurrent multi-user production workloads.
- The UI is an officer demo workspace, not a complete production identity/authentication system. Authentication, role-based permissions, audit policy, encryption/key management, deployment hardening and load testing remain future work.
- The queue and checkpoint tables are stored in SQLite. The optional queue worker can be started with `python -m agentic.job_worker --workers 2` after the API has initialized the schema.
- ClearFile flags discrepancies; it does not establish fraud or automatically approve/reject applicants.

## UI refinement update
- The React workspace now uses a full-width responsive content area.
- Typography is standardised on Inter for interface text and Manrope for headings.
- The document intake page now has one visible `Choose documents` control. The native file input is hidden and triggered by that single accessible label; multiple files can still be selected in one action.
- Removed the non-functional Settings shortcut and decorative officer profile from the sidebar so the interface does not advertise controls that are not implemented.
- The header now checks `/api/health` and displays the actual API connection state.


## Version 2.3 – Application history protection

- A fresh application reference is generated whenever **New application** is opened.
- Selected files are cleared when starting a new application.
- The API rejects duplicate application references (HTTP 409) instead of overwriting an existing case.
- Existing SQLite data is not reset or deleted by this update. Keep your existing `data/clearfile.db` when moving to this version if you want to retain your local history.
