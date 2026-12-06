-- D1 database: ai-revenue-os (id 75409c05-7952-4a20-8c39-60e41814a47d)
CREATE TABLE IF NOT EXISTS leads (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  created_at TEXT NOT NULL DEFAULT (datetime('now')),
  brand TEXT NOT NULL,              -- 'A' (Hollyhop) or 'B' (services)
  name TEXT, email TEXT, phone TEXT, country TEXT, business TEXT,
  source TEXT,                      -- tt / ig / yt / fb / whop / affiliate / marketplace
  consent_call INTEGER NOT NULL DEFAULT 0,   -- 1 = ticked "call me" consent box
  consent_text TEXT,                -- exact consent wording shown, for the record
  ip TEXT, user_agent TEXT,
  status TEXT NOT NULL DEFAULT 'new' -- new / called / demo / won / lost
);
CREATE TABLE IF NOT EXISTS sales (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  created_at TEXT NOT NULL DEFAULT (datetime('now')),
  provider TEXT NOT NULL DEFAULT 'whop',
  event TEXT, product TEXT, amount_cents INTEGER, currency TEXT,
  ref TEXT,                         -- tracked link / affiliate
  raw TEXT
);
CREATE TABLE IF NOT EXISTS posts (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  created_at TEXT NOT NULL DEFAULT (datetime('now')),
  video_id TEXT, platform TEXT, remote_id TEXT, result TEXT
);
CREATE TABLE IF NOT EXISTS clicks (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  created_at TEXT NOT NULL DEFAULT (datetime('now')),
  slug TEXT, source TEXT, country TEXT
);
CREATE TABLE IF NOT EXISTS telegram_messages (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  created_at TEXT NOT NULL DEFAULT (datetime('now')),
  chat_id TEXT, from_user TEXT, text TEXT,
  dispatched INTEGER NOT NULL DEFAULT 0  -- 1 once the GH Actions ops agent has been triggered
);
CREATE INDEX IF NOT EXISTS idx_leads_brand ON leads(brand, created_at);
CREATE INDEX IF NOT EXISTS idx_sales_time ON sales(created_at);
CREATE INDEX IF NOT EXISTS idx_telegram_time ON telegram_messages(created_at);
