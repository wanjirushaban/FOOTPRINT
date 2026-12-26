-- Footprint database schema
-- Matches SDS Section 4 (Data Modeling) — 3NF, UUID surrogate keys
-- Run this manually if not using SQLAlchemy's auto-create (see app/main.py lifespan)

CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

CREATE TABLE IF NOT EXISTS users (
    user_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    username VARCHAR(100) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    role VARCHAR(20) NOT NULL CHECK (role IN ('investigator', 'supervisor')),
    created_at TIMESTAMP NOT NULL DEFAULT NOW(),
    last_login TIMESTAMP
);

CREATE TABLE IF NOT EXISTS case_queries (
    query_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL REFERENCES users(user_id),
    identifier_value VARCHAR(255) NOT NULL,
    identifier_type VARCHAR(20) NOT NULL CHECK (identifier_type IN ('email', 'username', 'domain', 'ip')),
    modules_selected TEXT[] NOT NULL,
    created_at TIMESTAMP NOT NULL DEFAULT NOW(),
    status VARCHAR(20) NOT NULL DEFAULT 'pending' CHECK (status IN ('pending', 'running', 'complete', 'failed'))
);

CREATE TABLE IF NOT EXISTS module_results (
    result_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    query_id UUID NOT NULL REFERENCES case_queries(query_id),
    module_name VARCHAR(50) NOT NULL,
    raw_data JSONB,
    normalised_data JSONB,
    status VARCHAR(20) NOT NULL CHECK (status IN ('success', 'timeout', 'error')),
    returned_at TIMESTAMP
);

CREATE TABLE IF NOT EXISTS correlations (
    correlation_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    query_id UUID NOT NULL REFERENCES case_queries(query_id),
    pattern_type VARCHAR(50) NOT NULL,
    matched_value TEXT NOT NULL,
    sources_matched TEXT[] NOT NULL,
    flagged_at TIMESTAMP NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS risk_summaries (
    risk_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    query_id UUID NOT NULL UNIQUE REFERENCES case_queries(query_id),
    risk_score INTEGER NOT NULL CHECK (risk_score >= 0 AND risk_score <= 100),
    key_findings JSONB,
    calculated_at TIMESTAMP NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS audit_logs (
    log_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL REFERENCES users(user_id),
    query_id UUID REFERENCES case_queries(query_id),
    action VARCHAR(100) NOT NULL,
    timestamp TIMESTAMP NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS reports (
    report_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    query_id UUID NOT NULL REFERENCES case_queries(query_id),
    generated_at TIMESTAMP NOT NULL DEFAULT NOW(),
    file_path VARCHAR(500),
    exported_by UUID REFERENCES users(user_id)
);

CREATE INDEX IF NOT EXISTS idx_case_queries_user ON case_queries(user_id);
CREATE INDEX IF NOT EXISTS idx_module_results_query ON module_results(query_id);
CREATE INDEX IF NOT EXISTS idx_correlations_query ON correlations(query_id);
CREATE INDEX IF NOT EXISTS idx_audit_logs_user ON audit_logs(user_id);
CREATE INDEX IF NOT EXISTS idx_audit_logs_timestamp ON audit_logs(timestamp DESC);
