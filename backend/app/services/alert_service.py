import json
from datetime import datetime

from sqlalchemy.orm import Session

from app.models import Alert, SecurityEvent, User


class AlertService:
    def __init__(self, db: Session):
        self.db = db

    def create_alert(
        self,
        *,
        user: User | None,
        alert_type: str,
        severity: str,
        message: str,
        source_ip: str | None = None,
        risk_score: int = 0,
    ) -> Alert:
        alert = Alert(
            user_id=user.id if user else None,
            alert_type=alert_type,
            severity=severity,
            message=message,
            source_ip=source_ip,
            risk_score=risk_score,
        )
        self.db.add(alert)
        payload = {
            "user": user.username if user else None,
            "alert_type": alert_type,
            "severity": severity,
            "message": message,
            "source_ip": source_ip,
            "risk_score": risk_score,
            "timestamp": datetime.utcnow().isoformat(),
        }
        self.db.add(SecurityEvent(event_type=alert_type, payload=json.dumps(payload), source="application"))
        self.db.commit()
        self.db.refresh(alert)
        return alert

    def send_email_notification(self, alert: Alert) -> str:
        return f"Email notification simulated for alert {alert.id}: {alert.message}"

    def qradar_forward(self, alert: Alert) -> dict[str, str]:
        return {
            "status": "forwarded" if alert.risk_score >= 60 else "queued",
            "siem": "IBM QRadar",
            "event_id": str(alert.id),
        }
