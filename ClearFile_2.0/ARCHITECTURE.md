# ClearFile 2.0 Architecture

## Runtime architecture
- React + Vite frontend communicates with FastAPI over HTTP.
- FastAPI invokes the existing Python document reader and verification modules.
- Evidence extraction, consistency comparison, anomaly analysis and memo generation remain deterministic Python components.
- SQLAlchemy persists applications, workflow checkpoints and background jobs in local SQLite (`data/clearfile.db`).
- MCP exposes application summary and field-finding tools.
- Gemini 2.5 Flash is used only by the optional conversational assistant.

## Workflow
1. Officer creates an application and uploads documents.
2. Document reader extracts readable text.
3. Evidence extraction identifies available fields and their source documents.
4. Consistency analysis compares values across documents.
5. Anomaly analysis flags observations for human attention; it does not prove fraud.
6. Memo generation consolidates findings.
7. A human reviewer records the review status and notes.

## Storage and scalability boundary
SQLite keeps this project easy to run locally without a separate database server. It is suitable for a prototype/demo, but it is not a claim of production multi-user scalability. A future deployment can migrate the SQLAlchemy persistence layer to PostgreSQL or MySQL, add authentication and role-based access, and run queue workers as separate processes.
