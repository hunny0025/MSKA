-- ============================================================================
-- Mizenboshi QA Assistant — Supabase Schema
-- Run this in the Supabase SQL Editor to create all tables
-- ============================================================================

-- 1. Users
CREATE TABLE IF NOT EXISTS users (
    id              text        PRIMARY KEY,
    username        text        UNIQUE NOT NULL,
    name            text        NOT NULL,
    role            text        NOT NULL,
    department      text        NOT NULL,
    password_hash   text        NOT NULL,
    active          boolean     DEFAULT true,
    created_at      timestamptz DEFAULT now()
);

-- 2. FAQs
CREATE TABLE IF NOT EXISTS faqs (
    id                      text        PRIMARY KEY DEFAULT 'faq_' || replace(gen_random_uuid()::text, '-', ''),
    question                text        NOT NULL,
    answer                  text        NOT NULL,
    department              text        DEFAULT 'QA',
    model                   text        DEFAULT 'All Models',
    team                    text,
    category                text,
    status                  text        DEFAULT 'published',
    helpful                 integer     DEFAULT 0,
    unhelpful               integer     DEFAULT 0,
    supporting_document_id  text,
    source                  text        DEFAULT 'manual',
    created_at              timestamptz DEFAULT now(),
    reviewed_at             timestamptz
);

-- 3. Documents (metadata only — PDFs stay on local filesystem)
CREATE TABLE IF NOT EXISTS documents (
    id                text        PRIMARY KEY,
    name              text        NOT NULL,
    model             text        NOT NULL,
    team              text        NOT NULL,
    category          text        NOT NULL,
    content           text,
    pages             jsonb,
    uploaded_at       timestamptz DEFAULT now(),
    revision          text        DEFAULT 'R1',
    approval_state    text        DEFAULT 'Approved',
    approval_comment  text,
    approved_by       text,
    owner             text,
    uploaded_by       text,
    uploaded_by_name  text,
    last_reviewed     timestamptz,
    size              integer,
    stored_name       text
);

-- 4. Escalation Tickets
CREATE TABLE IF NOT EXISTS escalations (
    id          text        PRIMARY KEY,
    name        text        NOT NULL,
    email       text        NOT NULL,
    phone       text        DEFAULT '',
    query       text        NOT NULL,
    department  text        NOT NULL,
    status      text        DEFAULT 'New',
    timestamp   timestamptz DEFAULT now()
);

-- 5. Audit Log
CREATE TABLE IF NOT EXISTS audit_log (
    id          text        PRIMARY KEY,
    timestamp   timestamptz DEFAULT now(),
    actor       text        NOT NULL,
    role        text,
    action      text        NOT NULL,
    target      text        DEFAULT '',
    details     jsonb       DEFAULT '{}'::jsonb
);

CREATE INDEX IF NOT EXISTS idx_audit_log_timestamp ON audit_log (timestamp DESC);

-- 6. Admin Settings (singleton row)
CREATE TABLE IF NOT EXISTS admin_settings (
    id          integer     PRIMARY KEY DEFAULT 1 CHECK (id = 1),
    settings    jsonb       NOT NULL,
    updated_at  timestamptz DEFAULT now()
);

-- 7. Knowledge Gaps (replaces unanswered_queries.log)
CREATE TABLE IF NOT EXISTS knowledge_gaps (
    id                serial      PRIMARY KEY,
    type              text        NOT NULL,
    query             text        NOT NULL,
    closest_match     text,
    confidence        real,
    matched_question  text,
    answer            text,
    created_at        timestamptz DEFAULT now()
);

CREATE INDEX IF NOT EXISTS idx_knowledge_gaps_created ON knowledge_gaps (created_at DESC);

-- 8. Dashboard Activity
CREATE TABLE IF NOT EXISTS dashboard_activity (
    id                  serial      PRIMARY KEY,
    query               text        NOT NULL,
    document_grounded   boolean     DEFAULT false,
    timestamp           timestamptz DEFAULT now()
);

CREATE INDEX IF NOT EXISTS idx_dashboard_activity_ts ON dashboard_activity (timestamp DESC);

-- ============================================================================
-- Row Level Security (RLS)
-- All access is server-side via service_role key which bypasses RLS.
-- These policies deny direct client/anon access to sensitive tables.
-- ============================================================================

ALTER TABLE users ENABLE ROW LEVEL SECURITY;
ALTER TABLE faqs ENABLE ROW LEVEL SECURITY;
ALTER TABLE documents ENABLE ROW LEVEL SECURITY;
ALTER TABLE escalations ENABLE ROW LEVEL SECURITY;
ALTER TABLE audit_log ENABLE ROW LEVEL SECURITY;
ALTER TABLE admin_settings ENABLE ROW LEVEL SECURITY;
ALTER TABLE knowledge_gaps ENABLE ROW LEVEL SECURITY;
ALTER TABLE dashboard_activity ENABLE ROW LEVEL SECURITY;

-- Deny all anon/authenticated access (service_role bypasses these)
CREATE POLICY "Deny anon access" ON users FOR ALL TO anon USING (false);
CREATE POLICY "Deny anon access" ON faqs FOR ALL TO anon USING (false);
CREATE POLICY "Deny anon access" ON documents FOR ALL TO anon USING (false);
CREATE POLICY "Deny anon access" ON escalations FOR ALL TO anon USING (false);
CREATE POLICY "Deny anon access" ON audit_log FOR ALL TO anon USING (false);
CREATE POLICY "Deny anon access" ON admin_settings FOR ALL TO anon USING (false);
CREATE POLICY "Deny anon access" ON knowledge_gaps FOR ALL TO anon USING (false);
CREATE POLICY "Deny anon access" ON dashboard_activity FOR ALL TO anon USING (false);

CREATE POLICY "Deny authenticated access" ON users FOR ALL TO authenticated USING (false);
CREATE POLICY "Deny authenticated access" ON audit_log FOR ALL TO authenticated USING (false);
CREATE POLICY "Deny authenticated access" ON admin_settings FOR ALL TO authenticated USING (false);
