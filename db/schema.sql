-- SafePay Copilot Database Schema
-- Postgres 15+ with pgvector extension

-- Enable required extensions
CREATE EXTENSION IF NOT EXISTS vector;
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Users table
CREATE TABLE IF NOT EXISTS users (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  handle TEXT NOT NULL UNIQUE,
  created_at TIMESTAMPTZ DEFAULT now(),
  updated_at TIMESTAMPTZ DEFAULT now()
);

-- Beneficiaries table
CREATE TABLE IF NOT EXISTS beneficiaries (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  user_id UUID REFERENCES users(id) ON DELETE CASCADE,
  name TEXT NOT NULL,
  acct_ref TEXT NOT NULL,
  phone TEXT,
  created_at TIMESTAMPTZ DEFAULT now(),
  updated_at TIMESTAMPTZ DEFAULT now(),
  UNIQUE(user_id, acct_ref)
);

-- Payments table
CREATE TABLE IF NOT EXISTS payments (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  user_id UUID REFERENCES users(id) ON DELETE CASCADE,
  beneficiary_id UUID REFERENCES beneficiaries(id) ON DELETE SET NULL,
  amount NUMERIC(18,2) NOT NULL,
  currency CHAR(3) NOT NULL DEFAULT 'SGD',
  memo TEXT,
  created_at TIMESTAMPTZ DEFAULT now(),
  updated_at TIMESTAMPTZ DEFAULT now(),
  status TEXT CHECK (status IN ('QUOTED','EXECUTED','CANCELLED')) NOT NULL DEFAULT 'QUOTED',
  quote_id UUID,
  idempotency_key TEXT UNIQUE
);

-- Risk events table
CREATE TABLE IF NOT EXISTS risk_events (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  payment_id UUID REFERENCES payments(id) ON DELETE CASCADE,
  tier TEXT CHECK (tier IN ('LOW','MEDIUM','HIGH')) NOT NULL,
  score NUMERIC(5,3) NOT NULL CHECK (score >= 0 AND score <= 1),
  sources JSONB NOT NULL DEFAULT '[]',               -- raw vendor scores/reasons
  canonical_reasons TEXT[] NOT NULL DEFAULT ARRAY[]::TEXT[],
  cop_result TEXT CHECK (cop_result IN ('MATCH','CLOSE_MATCH','NO_MATCH','N/A')),
  explanation TEXT NOT NULL,
  policy_version TEXT NOT NULL,
  features JSONB NOT NULL DEFAULT '{}',              -- derived features (z-scores, device_seen, etc.)
  created_at TIMESTAMPTZ DEFAULT now()
);

-- Audit log table
CREATE TABLE IF NOT EXISTS audit_log (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  actor TEXT NOT NULL,                               -- 'system' or 'user:{id}'
  action TEXT NOT NULL,                              -- e.g., 'SHOW_WARNING','CLICK_COOL_OFF','EXECUTE_PAYMENT'
  target_id UUID,                                    -- e.g., payment_id
  payload JSONB DEFAULT '{}',
  created_at TIMESTAMPTZ DEFAULT now()
);

-- RAG documents table
CREATE TABLE IF NOT EXISTS rag_docs (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  title TEXT NOT NULL,
  source_url TEXT,
  region TEXT,                                       -- 'UK','SG','GLOBAL'
  doc_type TEXT,                                     -- 'policy','faq','scheme','regulator'
  effective_date DATE,
  version TEXT,
  content_md TEXT NOT NULL,
  created_at TIMESTAMPTZ DEFAULT now(),
  updated_at TIMESTAMPTZ DEFAULT now()
);

-- RAG chunks table
CREATE TABLE IF NOT EXISTS rag_chunks (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  doc_id UUID REFERENCES rag_docs(id) ON DELETE CASCADE,
  chunk_index INT NOT NULL,
  content TEXT NOT NULL,
  embedding vector(384),                             -- all-MiniLM-L6-v2 produces 384 dims
  meta JSONB DEFAULT '{}',                          -- {region, doc_type, effective_date}
  created_at TIMESTAMPTZ DEFAULT now(),
  UNIQUE(doc_id, chunk_index)
);

-- Alerts table (optional RSS/news panel)
CREATE TABLE IF NOT EXISTS alerts (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  title TEXT NOT NULL,
  source TEXT NOT NULL,
  published_at TIMESTAMPTZ,
  link TEXT NOT NULL UNIQUE,
  summary TEXT,
  created_at TIMESTAMPTZ DEFAULT now()
);

-- Indexes for performance
CREATE INDEX IF NOT EXISTS idx_beneficiaries_user_id ON beneficiaries(user_id);
CREATE INDEX IF NOT EXISTS idx_payments_user_id ON payments(user_id);
CREATE INDEX IF NOT EXISTS idx_payments_status ON payments(status);
CREATE INDEX IF NOT EXISTS idx_payments_created_at ON payments(created_at DESC);
CREATE INDEX IF NOT EXISTS idx_risk_events_payment_id ON risk_events(payment_id);
CREATE INDEX IF NOT EXISTS idx_risk_events_tier ON risk_events(tier);
CREATE INDEX IF NOT EXISTS idx_audit_log_actor ON audit_log(actor);
CREATE INDEX IF NOT EXISTS idx_audit_log_action ON audit_log(action);
CREATE INDEX IF NOT EXISTS idx_audit_log_created_at ON audit_log(created_at DESC);
CREATE INDEX IF NOT EXISTS idx_rag_docs_region ON rag_docs(region);
CREATE INDEX IF NOT EXISTS idx_rag_docs_doc_type ON rag_docs(doc_type);
CREATE INDEX IF NOT EXISTS idx_rag_chunks_doc_id ON rag_chunks(doc_id);

-- Vector similarity index for RAG embeddings (using HNSW for better performance)
CREATE INDEX IF NOT EXISTS idx_rag_chunks_embedding ON rag_chunks USING hnsw (embedding vector_cosine_ops);

-- Full-text search indexes for RAG (for BM25-style search)
ALTER TABLE rag_chunks ADD COLUMN IF NOT EXISTS content_tsv tsvector;
CREATE INDEX IF NOT EXISTS idx_rag_chunks_content_tsv ON rag_chunks USING gin(content_tsv);

-- Trigger to auto-update content_tsv
CREATE OR REPLACE FUNCTION rag_chunks_tsv_trigger() RETURNS trigger AS $$
BEGIN
  NEW.content_tsv := to_tsvector('english', COALESCE(NEW.content, ''));
  RETURN NEW;
END
$$ LANGUAGE plpgsql;

CREATE TRIGGER trig_rag_chunks_tsv BEFORE INSERT OR UPDATE ON rag_chunks
  FOR EACH ROW EXECUTE FUNCTION rag_chunks_tsv_trigger();

-- Function to update updated_at timestamp
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = now();
    RETURN NEW;
END;
$$ language 'plpgsql';

-- Triggers for updated_at
CREATE TRIGGER update_users_updated_at BEFORE UPDATE ON users
  FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_beneficiaries_updated_at BEFORE UPDATE ON beneficiaries
  FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_payments_updated_at BEFORE UPDATE ON payments
  FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_rag_docs_updated_at BEFORE UPDATE ON rag_docs
  FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

-- CoP registry view (for mock CoP service - will be populated via seed data)
-- This is just a simple table that acts as our mock registry
CREATE TABLE IF NOT EXISTS cop_registry (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  acct_ref TEXT NOT NULL UNIQUE,
  registered_name TEXT NOT NULL,
  created_at TIMESTAMPTZ DEFAULT now()
);

CREATE INDEX IF NOT EXISTS idx_cop_registry_acct_ref ON cop_registry(acct_ref);
