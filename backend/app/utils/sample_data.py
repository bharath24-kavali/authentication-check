from datetime import datetime, timedelta

from app.models import Alert, LoginEvent, User
from app.services.security_utils import hash_password


def seed_sample_data(db):
    if db.query(User).count():
        return

    users = [
        User(
            username="admin",
            email="admin@example.com",
            full_name="Security Admin",
            password_hash=hash_password("Admin@12345"),
            mfa_enabled=True,
        ),
        User(
            username="john",
            email="john@example.com",
            full_name="John Carter",
            password_hash=hash_password("Password@123"),
            mfa_enabled=True,
        ),
        User(
            username="sara",
            email="sara@example.com",
            full_name="Sara Ahmed",
            password_hash=hash_password("Password@123"),
            mfa_enabled=True,
        ),
    ]
    db.add_all(users)
    db.commit()
    for user in users:
        db.refresh(user)

    now = datetime.utcnow()
    events = [
        LoginEvent(
            user_id=users[0].id,
            username=users[0].username,
            login_time=now - timedelta(minutes=45),
            failed_login_count=0,
            successful_login_count=1,
            browser="Chrome",
            operating_system="Windows",
            device_type="desktop",
            ip_address="10.0.0.15",
            country="India",
            timezone="UTC+05:30",
            user_agent="Mozilla/5.0 Chrome",
            device_fingerprint="seeded-fp-1",
            risk_score=12,
            risk_level="safe",
            login_result="success",
            action_taken="allow",
        ),
        LoginEvent(
            user_id=users[1].id,
            username=users[1].username,
            login_time=now - timedelta(minutes=22),
            failed_login_count=3,
            successful_login_count=0,
            browser="Firefox",
            operating_system="Linux",
            device_type="desktop",
            ip_address="185.44.1.13",
            country="Germany",
            timezone="UTC+01:00",
            user_agent="Mozilla/5.0 Firefox",
            device_fingerprint="seeded-fp-2",
            risk_score=78,
            risk_level="attack",
            login_result="blocked",
            action_taken="block",
        ),
    ]
    alerts = [
        Alert(
            user_id=users[1].id,
            alert_type="credential_stuffing",
            severity="high",
            message="Multiple failed logins detected for john",
            source_ip="185.44.1.13",
            risk_score=78,
        ),
        Alert(
            user_id=users[0].id,
            alert_type="unknown_device",
            severity="medium",
            message="New trusted device pending verification for admin",
            source_ip="10.0.0.15",
            risk_score=44,
        ),
    ]
    db.add_all(events + alerts)
    db.commit()
