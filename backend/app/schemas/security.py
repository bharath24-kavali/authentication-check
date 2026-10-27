from datetime import datetime

from pydantic import BaseModel, Field


class RiskAssessmentRequest(BaseModel):
    username: str
    failed_attempts: int = Field(ge=0)
    login_frequency: float = Field(ge=0)
    device_changes: int = Field(ge=0)
    location_changes: int = Field(ge=0)
    browser_changes: int = Field(ge=0)
    time_between_attempts: float = Field(ge=0)
    ip_reputation: str = "safe"
    unknown_device: bool = False
    impossible_travel: bool = False
    bot_detection: bool = False
    login_speed: float = Field(default=1.0, ge=0)


class RiskAssessmentResponse(BaseModel):
    risk_score: int
    risk_level: str
    recommendation: str
    factors: list[str]
    action_taken: str


class DashboardMetric(BaseModel):
    label: str
    value: int
    delta: float | None = None


class TimelinePoint(BaseModel):
    timestamp: datetime
    value: int


class ChatRequest(BaseModel):
    question: str


class ChatResponse(BaseModel):
    answer: str
    suggested_action: str | None = None


class TrustedDeviceView(BaseModel):
    id: int
    username: str
    fingerprint: str
    browser: str
    operating_system: str
    device_type: str
    country: str
    timezone: str
    first_seen_at: datetime
    last_seen_at: datetime
    is_trusted: bool


class AuditLogView(BaseModel):
    id: int
    username: str
    login_time: datetime
    ip_address: str
    device_type: str
    browser: str
    risk_score: int
    risk_level: str
    login_result: str
    action_taken: str
