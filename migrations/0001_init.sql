-- Samecall 画面モック用のテーブル（Cloudflare D1 / SQLite）
-- ws = 利用企業（テナント）。主な項目は列に出し、残りは data(JSON) に持つ
CREATE TABLE IF NOT EXISTS handovers   (ws TEXT NOT NULL, id TEXT NOT NULL, ord INTEGER, name TEXT, dept TEXT, kind TEXT, leave_date TEXT, data TEXT NOT NULL, updated_at TEXT, PRIMARY KEY (ws, id));
CREATE TABLE IF NOT EXISTS decisions   (ws TEXT NOT NULL, id TEXT NOT NULL, ord INTEGER, scene TEXT, rule TEXT, exception TEXT, category TEXT, depends_on TEXT, registered_by TEXT, registered_at TEXT, data TEXT NOT NULL, updated_at TEXT, PRIMARY KEY (ws, id));
CREATE TABLE IF NOT EXISTS issues      (ws TEXT NOT NULL, id TEXT NOT NULL, ord INTEGER, name TEXT, kind TEXT, status TEXT, owner TEXT, standard_id TEXT, data TEXT NOT NULL, updated_at TEXT, PRIMARY KEY (ws, id));
CREATE TABLE IF NOT EXISTS candidates  (ws TEXT NOT NULL, id TEXT NOT NULL, ord INTEGER, who TEXT, quote TEXT, scene TEXT, status TEXT, data TEXT NOT NULL, updated_at TEXT, PRIMARY KEY (ws, id));
CREATE TABLE IF NOT EXISTS people      (ws TEXT NOT NULL, id TEXT NOT NULL, ord INTEGER, name TEXT, dept TEXT, title TEXT, status TEXT, data TEXT NOT NULL, updated_at TEXT, PRIMARY KEY (ws, id));
CREATE TABLE IF NOT EXISTS departments (ws TEXT NOT NULL, id TEXT NOT NULL, ord INTEGER, name TEXT, parent TEXT, head TEXT, data TEXT NOT NULL, updated_at TEXT, PRIMARY KEY (ws, id));
CREATE TABLE IF NOT EXISTS ai_skills   (ws TEXT NOT NULL, id TEXT NOT NULL, ord INTEGER, mode TEXT, status TEXT, data TEXT NOT NULL, updated_at TEXT, PRIMARY KEY (ws, id));
CREATE TABLE IF NOT EXISTS ai_handoffs (ws TEXT NOT NULL, id TEXT NOT NULL, ord INTEGER, name TEXT, data TEXT NOT NULL, updated_at TEXT, PRIMARY KEY (ws, id));
CREATE TABLE IF NOT EXISTS guardrails  (ws TEXT NOT NULL, id TEXT NOT NULL, ord INTEGER, kind TEXT, name TEXT, status TEXT, data TEXT NOT NULL, updated_at TEXT, PRIMARY KEY (ws, id));
CREATE TABLE IF NOT EXISTS ai_clients  (ws TEXT NOT NULL, id TEXT NOT NULL, ord INTEGER, name TEXT, status TEXT, data TEXT NOT NULL, updated_at TEXT, PRIMARY KEY (ws, id));
CREATE TABLE IF NOT EXISTS ai_logs     (ws TEXT NOT NULL, id TEXT NOT NULL, ord INTEGER, at TEXT, ai TEXT, user_name TEXT, question TEXT, result TEXT, decision_id TEXT, data TEXT NOT NULL, updated_at TEXT, PRIMARY KEY (ws, id));
CREATE TABLE IF NOT EXISTS meta        (ws TEXT NOT NULL, id TEXT NOT NULL, ord INTEGER, data TEXT NOT NULL, updated_at TEXT, PRIMARY KEY (ws, id));
