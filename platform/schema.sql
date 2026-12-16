-- NMU pilot 001. Bedragen in centen, korting in basispunten, tijd in UTC epoch.
CREATE TABLE IF NOT EXISTS companies(
 id TEXT PRIMARY KEY, name TEXT NOT NULL, kvk TEXT NOT NULL UNIQUE,
 active INTEGER NOT NULL DEFAULT 1, verified INTEGER NOT NULL DEFAULT 0,
 available INTEGER NOT NULL DEFAULT 1, certs TEXT NOT NULL DEFAULT '', created BIGINT NOT NULL
);
CREATE TABLE IF NOT EXISTS users(
 id TEXT PRIMARY KEY, email TEXT NOT NULL UNIQUE, name TEXT NOT NULL, password TEXT NOT NULL,
 company TEXT NOT NULL REFERENCES companies, role TEXT NOT NULL CHECK(role IN ('owner','member','admin')),
 active INTEGER NOT NULL DEFAULT 1, verified INTEGER NOT NULL DEFAULT 0, accepted BIGINT NOT NULL,
 otp TEXT NOT NULL DEFAULT ''
);
CREATE TABLE IF NOT EXISTS tokens(
 digest TEXT PRIMARY KEY, person TEXT NOT NULL REFERENCES users, purpose TEXT NOT NULL,
 expires BIGINT NOT NULL
);
CREATE TABLE IF NOT EXISTS machines(
 id TEXT PRIMARY KEY, company TEXT NOT NULL REFERENCES companies, name TEXT NOT NULL, tech TEXT NOT NULL,
 materials TEXT NOT NULL, x INTEGER NOT NULL, y INTEGER NOT NULL, z INTEGER NOT NULL,
 minimum INTEGER NOT NULL, maximum INTEGER NOT NULL, active INTEGER NOT NULL DEFAULT 1
);
CREATE TABLE IF NOT EXISTS capacity(
 id TEXT PRIMARY KEY, machine TEXT NOT NULL REFERENCES machines, week TEXT NOT NULL,
 hours INTEGER NOT NULL, discount INTEGER NOT NULL, state TEXT NOT NULL DEFAULT 'open',
 UNIQUE(machine,week)
);
CREATE TABLE IF NOT EXISTS requests(
 id TEXT PRIMARY KEY, buyer TEXT NOT NULL REFERENCES companies, title TEXT NOT NULL,
 deadline TEXT NOT NULL, planning TEXT NOT NULL, nda INTEGER NOT NULL, cert TEXT NOT NULL,
 state TEXT NOT NULL DEFAULT 'draft', created BIGINT NOT NULL
);
CREATE TABLE IF NOT EXISTS parts(
 id TEXT PRIMARY KEY, request TEXT NOT NULL REFERENCES requests, item TEXT NOT NULL, revision TEXT NOT NULL,
 tech TEXT NOT NULL, material TEXT NOT NULL, qty INTEGER NOT NULL, x INTEGER NOT NULL, y INTEGER NOT NULL,
 z INTEGER NOT NULL, specs TEXT NOT NULL, position INTEGER NOT NULL, UNIQUE(request,position)
);
CREATE TABLE IF NOT EXISTS drawings(
 id TEXT PRIMARY KEY, part TEXT NOT NULL REFERENCES parts, ext TEXT NOT NULL, data BYTEA NOT NULL
);
CREATE TABLE IF NOT EXISTS invitations(
 id TEXT PRIMARY KEY, request TEXT NOT NULL REFERENCES requests, supplier TEXT NOT NULL REFERENCES companies,
 alias TEXT NOT NULL, sent BIGINT, accepted BIGINT, signer TEXT REFERENCES users, declined INTEGER DEFAULT 0,
 UNIQUE(request,supplier), UNIQUE(request,alias)
);
CREATE TABLE IF NOT EXISTS bids(
 id TEXT PRIMARY KEY, invitation TEXT UNIQUE NOT NULL REFERENCES invitations, delivery TEXT NOT NULL, valid TEXT NOT NULL,
 setup BIGINT NOT NULL, shipping BIGINT NOT NULL, discount INTEGER NOT NULL, saving BIGINT NOT NULL, total BIGINT NOT NULL,
 capacity TEXT REFERENCES capacity, conditions TEXT NOT NULL, created BIGINT NOT NULL
);
CREATE TABLE IF NOT EXISTS prices(
 bid TEXT NOT NULL REFERENCES bids, part TEXT NOT NULL REFERENCES parts, unit BIGINT NOT NULL,
 PRIMARY KEY(bid,part)
);
CREATE TABLE IF NOT EXISTS orders(
 id TEXT PRIMARY KEY, request TEXT UNIQUE NOT NULL REFERENCES requests, bid TEXT UNIQUE NOT NULL REFERENCES bids,
 created BIGINT NOT NULL, state TEXT NOT NULL DEFAULT 'confirmed', delivered BIGINT, rating INTEGER, review TEXT
);
CREATE TABLE IF NOT EXISTS messages(
 id TEXT PRIMARY KEY, invitation TEXT NOT NULL REFERENCES invitations, sender TEXT NOT NULL REFERENCES users,
 body TEXT NOT NULL, created BIGINT NOT NULL
);
CREATE TABLE IF NOT EXISTS notifications(
 id TEXT PRIMARY KEY, person TEXT NOT NULL REFERENCES users, subject TEXT NOT NULL, body TEXT NOT NULL,
 target TEXT NOT NULL, created BIGINT NOT NULL, seen INTEGER DEFAULT 0, sent BIGINT, dedup TEXT UNIQUE
);
CREATE TABLE IF NOT EXISTS events(
 id TEXT PRIMARY KEY, actor TEXT, action TEXT NOT NULL, target TEXT NOT NULL, created BIGINT NOT NULL
);
CREATE INDEX IF NOT EXISTS machine_search ON machines(tech,active);
CREATE INDEX IF NOT EXISTS inv_supplier ON invitations(supplier,sent);
CREATE INDEX IF NOT EXISTS request_owner ON requests(buyer);
CREATE INDEX IF NOT EXISTS notice_owner ON notifications(person,created);
CREATE INDEX IF NOT EXISTS thread ON messages(invitation,created);
CREATE INDEX IF NOT EXISTS part_request ON parts(request);

CREATE TABLE IF NOT EXISTS bookmarks(
 company TEXT NOT NULL REFERENCES companies, bid TEXT NOT NULL REFERENCES bids,
 PRIMARY KEY(company,bid)
);

-- 002. Additief zodat bestaande pilotdatabases bruikbaar blijven.
CREATE TABLE IF NOT EXISTS specifications(
 object_id TEXT PRIMARY KEY, attributes TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS flex_quotes(
 bid TEXT PRIMARY KEY REFERENCES bids, hours INTEGER NOT NULL CHECK(hours>0)
);
CREATE TABLE IF NOT EXISTS coverage(
 request TEXT NOT NULL REFERENCES requests, company TEXT NOT NULL REFERENCES companies,
 created BIGINT NOT NULL, PRIMARY KEY(request,company)
);
CREATE TABLE IF NOT EXISTS versions(
 id TEXT PRIMARY KEY, bid TEXT NOT NULL REFERENCES bids, snapshot TEXT NOT NULL, created BIGINT NOT NULL
);
CREATE TABLE IF NOT EXISTS milestones(
 id TEXT PRIMARY KEY, order_id TEXT NOT NULL REFERENCES orders, state TEXT NOT NULL, created BIGINT NOT NULL
);
CREATE INDEX IF NOT EXISTS quotes_by_period ON bids(capacity);
CREATE INDEX IF NOT EXISTS events_by_action ON events(action,created);
CREATE INDEX IF NOT EXISTS versions_by_bid ON versions(bid,created);

CREATE TABLE IF NOT EXISTS workshops(
 company TEXT PRIMARY KEY REFERENCES companies, town TEXT NOT NULL, domestic INTEGER NOT NULL,
 lead INTEGER NOT NULL, digestmail INTEGER NOT NULL, flexmail INTEGER NOT NULL
);
CREATE TABLE IF NOT EXISTS sourcing(
 request TEXT PRIMARY KEY REFERENCES requests, domestic INTEGER NOT NULL, folder TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS catalog(
 part TEXT PRIMARY KEY REFERENCES parts, article TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS relations(
 buyer TEXT REFERENCES companies, supplier TEXT REFERENCES companies, preference TEXT NOT NULL,
 PRIMARY KEY(buyer,supplier)
);
CREATE TABLE IF NOT EXISTS bid_options(
 bid TEXT PRIMARY KEY REFERENCES bids, payload TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS responses(
 invitation TEXT PRIMARY KEY REFERENCES invitations, responded BIGINT NOT NULL
);
CREATE TABLE IF NOT EXISTS support(
 id TEXT PRIMARY KEY, company TEXT NOT NULL REFERENCES companies, topic TEXT NOT NULL,
 body TEXT NOT NULL, created BIGINT NOT NULL, answer TEXT NOT NULL DEFAULT ''
);
CREATE TABLE IF NOT EXISTS withdrawals(
 invitation TEXT PRIMARY KEY REFERENCES invitations, created BIGINT NOT NULL
);

CREATE TABLE IF NOT EXISTS instance_info(
 id INTEGER PRIMARY KEY CHECK(id=1), instance_id TEXT NOT NULL, account_key_id TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS recovery_codes(
 person TEXT NOT NULL REFERENCES users, digest TEXT NOT NULL, PRIMARY KEY(person,digest)
);
CREATE TABLE IF NOT EXISTS second_factor_usage(
 person TEXT PRIMARY KEY REFERENCES users, last_step BIGINT NOT NULL
);
CREATE TABLE IF NOT EXISTS maintenance_status(
 job TEXT PRIMARY KEY, checked BIGINT NOT NULL, succeeded BIGINT, state TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS recovery_sessions(
 session_digest TEXT PRIMARY KEY REFERENCES tokens(digest) ON DELETE CASCADE,
 expires BIGINT NOT NULL
);
CREATE TABLE IF NOT EXISTS delivery_attempts(
 notice TEXT PRIMARY KEY REFERENCES notifications(id) ON DELETE CASCADE,
 attempts INTEGER NOT NULL, state TEXT NOT NULL, started BIGINT NOT NULL, retry_at BIGINT
);
CREATE INDEX IF NOT EXISTS delivery_queue ON notifications(sent,created);
