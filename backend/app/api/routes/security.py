from datetime import datetime, timedelta

from fastapi import APIRouter, Depends, Query
from sqlalchemy import desc, func
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models import Alert, LoginEvent, TrustedDevice, User
from app.schemas.security import (
    AuditLogView,
    ChatRequest,
    ChatResponse,
    RiskAssessmentRequest,
    RiskAssessmentResponse,
    TrustedDeviceView,
)
from app.services.alert_service import AlertService
from app.services.ip_reputation import classify_ip
from app.services.risk_engine import evaluate_risk

router = APIRouter(prefix="/security", tags=["security"])


@router.post("/assess-risk", response_model=RiskAssessmentResponse)
def assess_risk(payload: RiskAssessmentRequest):
    ip_info = classify_ip(payload.ip_reputation)
    outcome = evaluate_risk(
        failed_attempts=payload.failed_attempts,
        login_frequency=payload.login_frequency,
        device_changes=payload.device_changes,
        location_changes=payload.location_changes,
        browser_changes=payload.browser_changes,
        time_between_attempts=payload.time_between_attempts,
        unknown_device=payload.unknown_device,
        impossible_travel=payload.impossible_travel,
        bot_detection=payload.bot_detection,
        login_speed=payload.login_speed,
        ip_reputation=ip_info,
    )
    return RiskAssessmentResponse(
        risk_score=outcome.risk_score,
        risk_level=outcome.risk_level,
        recommendation=outcome.recommendation,
        factors=outcome.factors,
        action_taken=outcome.action_taken,
    )


@router.get("/dashboard/summary")
def summary(db: Session = Depends(get_db)):
    total_users = db.query(func.count(User.id)).scalar() or 0
    successful_logins = db.query(func.count(LoginEvent.id)).filter(LoginEvent.login_result == "success").scalar() or 0
    failed_logins = db.query(func.count(LoginEvent.id)).filter(LoginEvent.login_result != "success").scalar() or 0
    credential_stuffing_attempts = db.query(func.count(Alert.id)).filter(Alert.alert_type == "credential_stuffing").scalar() or 0
    blocked_accounts = db.query(func.count(User.id)).filter(User.is_locked.is_(True)).scalar() or 0
    high_risk_ips = db.query(func.count(LoginEvent.id)).filter(LoginEvent.risk_score >= 60).scalar() or 0
    mfa_requests = db.query(func.count(Alert.id)).filter(Alert.alert_type == "mfa_request").scalar() or 0
    captcha_challenges = db.query(func.count(LoginEvent.id)).filter(LoginEvent.action_taken == "captcha").scalar() or 0
    qradar_status = {
        "status": "connected" if credential_stuffing_attempts or high_risk_ips else "idle",
        "enabled": True,
        "last_sync": datetime.utcnow().isoformat(),
    }
    return {
        "metrics": {
            "total_users": total_users,
            "successful_logins": successful_logins,
            "failed_logins": failed_logins,
            "credential_stuffing_attempts": credential_stuffing_attempts,
            "blocked_accounts": blocked_accounts,
            "high_risk_ips": high_risk_ips,
            "mfa_requests": mfa_requests,
            "captcha_challenges": captcha_challenges,
        },
        "qradar": qradar_status,
    }


@router.get("/dashboard/timeline")
def timeline(db: Session = Depends(get_db)):
    events = db.query(LoginEvent).order_by(LoginEvent.login_time.asc()).all()
    return [
        {"timestamp": event.login_time.isoformat(), "value": event.risk_score, "label": event.username}
        for event in events
    ]


@router.get("/dashboard/activity")
def activity(db: Session = Depends(get_db), limit: int = Query(20, ge=1, le=100)):
    events = db.query(LoginEvent).order_by(desc(LoginEvent.login_time)).limit(limit).all()
    return [
        {
            "user": event.username,
            "timestamp": event.login_time.isoformat(),
            "ip": event.ip_address,
            "device": event.device_type,
            "browser": event.browser,
            "risk_score": event.risk_score,
            "result": event.login_result,
            "action": event.action_taken,
        }
        for event in events
    ]


@router.get("/dashboard/distribution")
def distribution(db: Session = Depends(get_db)):
    safe = db.query(func.count(LoginEvent.id)).filter(LoginEvent.risk_score <= 30).scalar() or 0
    suspicious = db.query(func.count(LoginEvent.id)).filter(LoginEvent.risk_score.between(31, 60)).scalar() or 0
    attack = db.query(func.count(LoginEvent.id)).filter(LoginEvent.risk_score > 60).scalar() or 0
    return [
        {"name": "Safe", "value": safe},
        {"name": "Suspicious", "value": suspicious},
        {"name": "Attack", "value": attack},
    ]


@router.get("/dashboard/browsers")
def browsers(db: Session = Depends(get_db)):
    rows = db.query(LoginEvent.browser, func.count(LoginEvent.id)).group_by(LoginEvent.browser).all()
    return [{"name": browser, "value": count} for browser, count in rows]


@router.get("/dashboard/countries")
def countries(db: Session = Depends(get_db)):
    rows = db.query(LoginEvent.country, func.count(LoginEvent.id)).group_by(LoginEvent.country).all()
    return [{"name": country, "value": count} for country, count in rows]


@router.get("/dashboard/heatmap")
def heatmap(db: Session = Depends(get_db)):
    rows = db.query(LoginEvent.country, LoginEvent.risk_level, func.count(LoginEvent.id)).group_by(LoginEvent.country, LoginEvent.risk_level).all()
    return [{"country": country, "level": level, "value": count} for country, level, count in rows]


@router.get("/dashboard/alerts")
def alerts(db: Session = Depends(get_db), limit: int = Query(10, ge=1, le=50)):
    rows = db.query(Alert).order_by(desc(Alert.created_at)).limit(limit).all()
    return [
        {
            "id": row.id,
            "type": row.alert_type,
            "severity": row.severity,
            "message": row.message,
            "created_at": row.created_at.isoformat(),
            "source_ip": row.source_ip,
            "risk_score": row.risk_score,
            "is_read": row.is_read,
        }
        for row in rows
    ]


@router.get("/dashboard/statistics")
def statistics(db: Session = Depends(get_db)):
    rows = db.query(LoginEvent).all()
    device_stats: dict[str, int] = {}
    browser_stats: dict[str, int] = {}
    for row in rows:
        device_stats[row.device_type] = device_stats.get(row.device_type, 0) + 1
        browser_stats[row.browser] = browser_stats.get(row.browser, 0) + 1
    return {"devices": device_stats, "browsers": browser_stats}


@router.get("/dashboard/devices", response_model=list[TrustedDeviceView])
def devices(db: Session = Depends(get_db), limit: int = Query(50, ge=1, le=100)):
    rows = db.query(TrustedDevice, User.username).join(User, User.id == TrustedDevice.user_id).order_by(desc(TrustedDevice.last_seen_at)).limit(limit).all()
    return [
        {
            "id": device.id,
            "username": username,
            "fingerprint": device.fingerprint,
            "browser": device.browser,
            "operating_system": device.operating_system,
            "device_type": device.device_type,
            "country": device.country,
            "timezone": device.timezone,
            "first_seen_at": device.first_seen_at,
            "last_seen_at": device.last_seen_at,
            "is_trusted": device.is_trusted,
        }
        for device, username in rows
    ]


@router.get("/audit-logs", response_model=list[AuditLogView])
def audit_logs(db: Session = Depends(get_db), limit: int = Query(100, ge=1, le=200)):
    rows = db.query(LoginEvent).order_by(desc(LoginEvent.login_time)).limit(limit).all()
    return [
        {
            "id": row.id,
            "username": row.username,
            "login_time": row.login_time,
            "ip_address": row.ip_address,
            "device_type": row.device_type,
            "browser": row.browser,
            "risk_score": row.risk_score,
            "risk_level": row.risk_level,
            "login_result": row.login_result,
            "action_taken": row.action_taken,
        }
        for row in rows
    ]


@router.get("/dashboard/model-status")
def model_status():
    from app.services.ml_service import get_model

    model = get_model()
    return {"loaded": model.is_trained, "artifact": "risk_model.joblib"}


@router.post("/chatbot", response_model=ChatResponse)
def chatbot(payload: ChatRequest, db: Session = Depends(get_db)):
    question = payload.question.lower()
    alerts = db.query(Alert).count()
    locked = db.query(User).filter(User.is_locked.is_(True)).count()
    high_risk_ips = db.query(LoginEvent.ip_address).filter(LoginEvent.risk_score >= 60).distinct().count()
    weekly_events = db.query(LoginEvent).filter(LoginEvent.login_time >= datetime.utcnow() - timedelta(days=7)).count()

    if "today" in question and "attack" in question:
        return ChatResponse(answer=f"There are {alerts} security alerts in the system today.", suggested_action="Review alert feed")
    if "locked" in question:
        return ChatResponse(answer=f"There are {locked} locked accounts.", suggested_action="Unlock after verification")
    if "high-risk ip" in question or "high risk ip" in question:
        return ChatResponse(answer=f"There are {high_risk_ips} high-risk IPs recorded.", suggested_action="Inspect IP reputation")
    if "weekly" in question:
        return ChatResponse(answer=f"The past 7 days contain {weekly_events} login events.", suggested_action="Generate weekly summary")
    if "security report" in question:
        return ChatResponse(answer="Security report generation is ready. Export dashboard metrics and alerts to PDF.", suggested_action="Export report")
    return ChatResponse(answer="I can summarize attacks, locked accounts, high-risk IPs, weekly activity, and security reports.", suggested_action="Ask about attacks or locked accounts")
