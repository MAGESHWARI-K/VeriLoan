# ClearFile 2.0 Category 2 workflow

The supervisor-worker workflow and deterministic Python workers are retained from the supplied prototype. Workflow checkpoints and queued jobs now use the shared SQLite database stored in `data/clearfile.db`.

- EvidenceWorker: summarises extracted evidence coverage.
- ConsistencyWorker: reports mismatched and unavailable fields.
- RiskWorker: surfaces anomaly items for officer attention.
- Supervisor: dispatches workers concurrently, validates their results, aggregates flags and saves a checkpoint.
- Retry policy: bounded worker retries; failed workers remain visible.
- Human decision: workflow decision remains `NOT_DECIDED`; no worker approves or rejects an application.
- MCP tools: `get_application_summary` and `list_field_findings` continue to read application data through `utils.storage`.

Run the API first so SQLAlchemy creates the SQLite tables, then run background jobs if needed:

```powershell
python -m agentic.job_worker --workers 2
```

The queue uses SQLite row updates to claim queued work. Production deployment should additionally use a dedicated queue service/worker orchestration, stronger lease handling, role-based access controls, encrypted secrets, backups, monitoring and load tests.
