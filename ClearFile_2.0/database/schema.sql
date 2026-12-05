-- Reference SQLite schema. The application creates these tables automatically
-- from SQLAlchemy metadata on backend startup; this file is for inspection only.
CREATE TABLE IF NOT EXISTS applications (
  application_id TEXT PRIMARY KEY,
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
  documents TEXT,
  extracted TEXT,
  findings TEXT,
  anomalies TEXT,
  memo TEXT,
  review_status TEXT NOT NULL DEFAULT 'Pending review',
  review_notes TEXT
);

CREATE TABLE IF NOT EXISTS workflow_runs (
  run_id TEXT PRIMARY KEY,
  app_id TEXT,
  status TEXT,
  state_json TEXT,
  updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX IF NOT EXISTS idx_workflow_runs_app ON workflow_runs(app_id);

CREATE TABLE IF NOT EXISTS workflow_jobs (
  job_id TEXT PRIMARY KEY,
  application_id TEXT NOT NULL,
  status TEXT NOT NULL,
  attempts INTEGER NOT NULL DEFAULT 0,
  result_json TEXT,
  error_message TEXT,
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
  worker_id TEXT
);
CREATE INDEX IF NOT EXISTS idx_workflow_jobs_app ON workflow_jobs(application_id);
CREATE INDEX IF NOT EXISTS idx_workflow_jobs_status_created ON workflow_jobs(status, created_at);
