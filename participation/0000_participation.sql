CREATE TABLE devices (
  id TEXT PRIMARY KEY, projects TEXT NOT NULL, mode TEXT NOT NULL DEFAULT 'active',
  created INTEGER NOT NULL
);
--> statement-breakpoint
CREATE TABLE units (
  project TEXT NOT NULL, seed INTEGER NOT NULL CHECK(seed BETWEEN 0 AND 255),
  state TEXT NOT NULL CHECK(state IN ('leased','open','accepted')), holder TEXT NOT NULL,
  generation INTEGER NOT NULL, expires INTEGER NOT NULL, request_id TEXT NOT NULL,
  backend TEXT NOT NULL, receipt TEXT UNIQUE, digest TEXT, result TEXT, accepted_at INTEGER,
  PRIMARY KEY(project,seed)
);
--> statement-breakpoint
CREATE INDEX unit_owner ON units(holder,project,state);
--> statement-breakpoint
CREATE TABLE notes (
  receipt TEXT PRIMARY KEY, work_receipt TEXT NOT NULL, holder TEXT NOT NULL,
  locator TEXT NOT NULL, observation TEXT NOT NULL, next_check TEXT NOT NULL,
  state TEXT NOT NULL DEFAULT 'pending' CHECK(state IN ('pending','adopted','declined','published')),
  created INTEGER NOT NULL, reviewed INTEGER, UNIQUE(work_receipt,holder), FOREIGN KEY(work_receipt) REFERENCES units(receipt)
);
--> statement-breakpoint
CREATE TABLE registration_limits (bucket TEXT PRIMARY KEY, count INTEGER NOT NULL, day INTEGER NOT NULL);
