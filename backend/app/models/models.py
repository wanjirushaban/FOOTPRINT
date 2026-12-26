import uuid
from datetime import datetime

from sqlalchemy import (
    Column, String, DateTime, ForeignKey, Integer, Text, ARRAY, CheckConstraint
)
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import relationship

from app.core.database import Base


def gen_uuid():
    return uuid.uuid4()


class User(Base):
    __tablename__ = "users"

    user_id = Column(UUID(as_uuid=True), primary_key=True, default=gen_uuid)
    username = Column(String(100), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    role = Column(String(20), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    last_login = Column(DateTime, nullable=True)

    __table_args__ = (
        CheckConstraint("role IN ('investigator', 'supervisor')", name="ck_user_role"),
    )

    queries = relationship("CaseQuery", back_populates="user")
    audit_entries = relationship("AuditLog", back_populates="user")


class CaseQuery(Base):
    __tablename__ = "case_queries"

    query_id = Column(UUID(as_uuid=True), primary_key=True, default=gen_uuid)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.user_id"), nullable=False)
    identifier_value = Column(String(255), nullable=False)
    identifier_type = Column(String(20), nullable=False)
    modules_selected = Column(ARRAY(String), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    status = Column(String(20), nullable=False, default="pending")

    __table_args__ = (
        CheckConstraint(
            "identifier_type IN ('email', 'username', 'domain', 'ip')",
            name="ck_identifier_type",
        ),
        CheckConstraint(
            "status IN ('pending', 'running', 'complete', 'failed')",
            name="ck_query_status",
        ),
    )

    user = relationship("User", back_populates="queries")
    results = relationship("ModuleResult", back_populates="query", cascade="all, delete-orphan")
    correlations = relationship("Correlation", back_populates="query", cascade="all, delete-orphan")
    risk_summary = relationship("RiskSummary", back_populates="query", uselist=False, cascade="all, delete-orphan")
    reports = relationship("Report", back_populates="query", cascade="all, delete-orphan")


class ModuleResult(Base):
    __tablename__ = "module_results"

    result_id = Column(UUID(as_uuid=True), primary_key=True, default=gen_uuid)
    query_id = Column(UUID(as_uuid=True), ForeignKey("case_queries.query_id"), nullable=False)
    module_name = Column(String(50), nullable=False)
    raw_data = Column(JSONB, nullable=True)
    normalised_data = Column(JSONB, nullable=True)
    status = Column(String(20), nullable=False)
    returned_at = Column(DateTime, nullable=True)

    __table_args__ = (
        CheckConstraint("status IN ('success', 'timeout', 'error')", name="ck_result_status"),
    )

    query = relationship("CaseQuery", back_populates="results")


class Correlation(Base):
    __tablename__ = "correlations"

    correlation_id = Column(UUID(as_uuid=True), primary_key=True, default=gen_uuid)
    query_id = Column(UUID(as_uuid=True), ForeignKey("case_queries.query_id"), nullable=False)
    pattern_type = Column(String(50), nullable=False)
    matched_value = Column(Text, nullable=False)
    sources_matched = Column(ARRAY(String), nullable=False)
    flagged_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    query = relationship("CaseQuery", back_populates="correlations")


class RiskSummary(Base):
    __tablename__ = "risk_summaries"

    risk_id = Column(UUID(as_uuid=True), primary_key=True, default=gen_uuid)
    query_id = Column(UUID(as_uuid=True), ForeignKey("case_queries.query_id"), nullable=False, unique=True)
    risk_score = Column(Integer, nullable=False)
    key_findings = Column(JSONB, nullable=True)
    calculated_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    __table_args__ = (
        CheckConstraint("risk_score >= 0 AND risk_score <= 100", name="ck_risk_score_range"),
    )

    query = relationship("CaseQuery", back_populates="risk_summary")


class AuditLog(Base):
    __tablename__ = "audit_logs"

    log_id = Column(UUID(as_uuid=True), primary_key=True, default=gen_uuid)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.user_id"), nullable=False)
    query_id = Column(UUID(as_uuid=True), ForeignKey("case_queries.query_id"), nullable=True)
    action = Column(String(100), nullable=False)
    timestamp = Column(DateTime, default=datetime.utcnow, nullable=False)

    user = relationship("User", back_populates="audit_entries")


class Report(Base):
    __tablename__ = "reports"

    report_id = Column(UUID(as_uuid=True), primary_key=True, default=gen_uuid)
    query_id = Column(UUID(as_uuid=True), ForeignKey("case_queries.query_id"), nullable=False)
    generated_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    file_path = Column(String(500), nullable=True)
    exported_by = Column(UUID(as_uuid=True), ForeignKey("users.user_id"), nullable=True)

    query = relationship("CaseQuery", back_populates="reports")
