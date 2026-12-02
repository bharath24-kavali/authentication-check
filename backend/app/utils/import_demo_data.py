"""Idempotently import the synthetic login dataset and ensure 1,000 demo users.

Run from the backend directory:
    python -m app.utils.import_demo_data

This script never deletes existing users or login events. It creates accounts with
random, undisclosed passwords intended for dashboard/demo data, not interactive use.
"""
from __future__ import annotations

import csv
import secrets
from datetime import datetime
from pathlib import Path

from sqlalchemy.exc import IntegrityError

from app.db.session import Base, SessionLocal, engine
from app.models import LoginEvent, User
from app.services.security_utils import hash_password

TARGET_USERS = 1000
CSV_PATH = Path(__file__).resolve().parents[3] / "sample-data" / "simulated_login_activity_1000.csv"


def _display_name(username: str) -> str:
    return " ".join(part.capitalize() for part in username.replace("_", ".").split("."))


def _unique_email(db, username: str) -> str:
    base = f"{username}@students.example.test"
    if not db.query(User).filter(User.email == base).first():
        return base
    suffix = 2
    while db.query(User).filter(User.email == f"{username}.{suffix}@students.example.test").first():
        suffix += 1
    return f"{username}.{suffix}@students.example.test"


def _parse_timestamp(value: str) -> datetime:
    # The SQLAlchemy model uses timezone-naive DateTime values.
    return datetime.fromisoformat(value.replace("Z", "+00:00")).replace(tzinfo=None)


def import_demo_data() -> tuple[int, int]:
    if not CSV_PATH.exists():
        raise FileNotFoundError(f"Could not find dataset: {CSV_PATH}")

    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        with CSV_PATH.open("r", encoding="utf-8-sig", newline="") as handle:
            records = list(csv.DictReader(handle))

        usernames = sorted({row["username"].strip() for row in records if row.get("username", "").strip()})
        user_by_name = {
            user.username: user
            for user in db.query(User).filter(User.username.in_(usernames)).all()
        }

        # Create accounts for each supplied student username.
        for username in usernames:
            if username in user_by_name:
                continue
            account = User(
                username=username,
                email=_unique_email(db, username),
                full_name=_display_name(username),
                # Random password is intentionally not printed or exposed.
                password_hash=hash_password(secrets.token_urlsafe(32)),
                is_active=True,
                is_locked=False,
                mfa_enabled=True,
            )
            db.add(account)
            try:
                db.flush()
                user_by_name[username] = account
            except IntegrityError:
                db.rollback()
                # A concurrent import may have created this account.
                existing = db.query(User).filter(User.username == username).first()
                if existing:
                    user_by_name[username] = existing
                else:
                    raise

        # Pad to 1,000 total database users using clearly labelled synthetic accounts.
        current_count = db.query(User).count()
        if current_count > TARGET_USERS:
            raise RuntimeError(
                f"The database already contains {current_count} users, more than the "
                f"{TARGET_USERS}-user target. No users were deleted."
            )

        demo_index = 1
        while current_count < TARGET_USERS:
            username = f"demo.user.{demo_index:04d}"
            demo_index += 1
            if db.query(User).filter(User.username == username).first():
                continue
            account = User(
                username=username,
                email=_unique_email(db, username),
                full_name=f"Synthetic Demo User {demo_index - 1:04d}",
                password_hash=hash_password(secrets.token_urlsafe(32)),
                is_active=True,
                is_locked=False,
                mfa_enabled=True,
            )
            db.add(account)
            db.flush()
            current_count += 1

        # Ensure all pending users are persisted before linking login events.
        db.commit()
        user_by_name = {
            user.username: user
            for user in db.query(User).filter(User.username.in_(usernames)).all()
        }

        # Import each event once; the generated device fingerprints are unique IDs.
        existing_fingerprints = {
            value for (value,) in db.query(LoginEvent.device_fingerprint).all()
        }
        imported_events = 0
        for row in records:
            fingerprint = row["device_fingerprint"]
            if fingerprint in existing_fingerprints:
                continue
            username = row["username"].strip()
            user = user_by_name.get(username)
            if user is None:
                continue
            event = LoginEvent(
                user_id=user.id,
                username=username,
                login_time=_parse_timestamp(row["login_time"]),
                failed_login_count=int(row["failed_login_count"]),
                successful_login_count=int(row["successful_login_count"]),
                browser=row["browser"],
                operating_system=row["operating_system"],
                device_type=row["device_type"],
                ip_address=row["ip_address"],
                country=row["country"],
                timezone=row["timezone"],
                user_agent=row["user_agent"],
                device_fingerprint=fingerprint,
                risk_score=int(row["risk_score"]),
                risk_level=row["risk_level"],
                login_result=row["login_result"],
                action_taken=row["action_taken"],
            )
            db.add(event)
            existing_fingerprints.add(fingerprint)
            imported_events += 1

        db.commit()
        final_users = db.query(User).count()
        final_events = db.query(LoginEvent).count()
        return final_users, imported_events
    finally:
        db.close()


if __name__ == "__main__":
    users, events_added = import_demo_data()
    print(f"Database users: {users}")
    print(f"New login events imported: {events_added}")
    print("Import complete. Synthetic demo accounts have random passwords and are not intended for login.")
