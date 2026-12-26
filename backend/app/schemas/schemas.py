import uuid
from datetime import datetime
from typing import Optional, List, Any

from pydantic import BaseModel, Field, field_validator


# ---------- Auth ----------

class UserCreate(BaseModel):
    username: str = Field(min_length=3, max_length=100)
    password: str = Field(min_length=8, max_length=255)
    role: str = "investigator"

    @field_validator("role")
    @classmethod
    def validate_role(cls, v):
        if v not in ("investigator", "supervisor"):
            raise ValueError("role must be 'investigator' or 'supervisor'")
        return v


class UserOut(BaseModel):
    user_id: uuid.UUID
    username: str
    role: str
    created_at: datetime
    last_login: Optional[datetime] = None

    class Config:
        from_attributes = True


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserOut


class LoginRequest(BaseModel):
    username: str
    password: str


# ---------- Case Query ----------

VALID_MODULES = {"breach_lookup", "social_media", "whois", "ip_geolocation", "github"}
VALID_IDENTIFIER_TYPES = {"email", "username", "domain", "ip"}


class CaseQueryCreate(BaseModel):
    identifier_value: str = Field(min_length=1, max_length=255)
    identifier_type: str
    modules_selected: List[str]

    @field_validator("identifier_type")
    @classmethod
    def check_identifier_type(cls, v):
        if v not in VALID_IDENTIFIER_TYPES:
            raise ValueError(f"identifier_type must be one of {VALID_IDENTIFIER_TYPES}")
        return v

    @field_validator("modules_selected")
    @classmethod
    def check_modules(cls, v):
        if not v:
            raise ValueError("at least one module must be selected")
        invalid = set(v) - VALID_MODULES
        if invalid:
            raise ValueError(f"invalid modules: {invalid}. Valid: {VALID_MODULES}")
        return v


class ModuleResultOut(BaseModel):
    result_id: uuid.UUID
    module_name: str
    normalised_data: Optional[Any] = None
    status: str
    returned_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class CorrelationOut(BaseModel):
    correlation_id: uuid.UUID
    pattern_type: str
    matched_value: str
    sources_matched: List[str]
    flagged_at: datetime

    class Config:
        from_attributes = True


class RiskSummaryOut(BaseModel):
    risk_score: int
    key_findings: Optional[Any] = None
    calculated_at: datetime

    class Config:
        from_attributes = True


class CaseQueryOut(BaseModel):
    query_id: uuid.UUID
    identifier_value: str
    identifier_type: str
    modules_selected: List[str]
    created_at: datetime
    status: str

    class Config:
        from_attributes = True


class InvestigationReport(BaseModel):
    query: CaseQueryOut
    results: List[ModuleResultOut]
    correlations: List[CorrelationOut]
    risk: Optional[RiskSummaryOut] = None


# ---------- Audit ----------

class AuditLogOut(BaseModel):
    log_id: uuid.UUID
    user_id: uuid.UUID
    username: Optional[str] = None
    query_id: Optional[uuid.UUID] = None
    action: str
    timestamp: datetime

    class Config:
        from_attributes = True
