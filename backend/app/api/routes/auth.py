from datetime import datetime, timedelta

from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy import desc
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models import LoginEvent, TrustedDevice, User
from app.schemas.auth import (
    AuthResponse,
    MFAVerifyRequest,
    MeResponse,
    PasswordResetConfirm,
    PasswordResetRequest,
    TokenResponse,
    UserCreate,
    UserLogin,
)
from app.services.alert_service import AlertService
from app.services.device_service import build_fingerprint, infer_browser, infer_device_type, infer_os
from app.services.ip_reputation import classify_ip
from app.services.ml_service import get_model
from app.services.risk_engine import evaluate_risk
from app.services.security_utils import create_access_token, generate_otp, hash_password, hash_token, secure_compare, verify_password

router = APIRouter(prefix="/auth", tags=["auth"])

_challenge_store: dict[str, dict[str, object]] = {}


def _store_challenge(username: str, challenge_type: str, otp: str, expires_at: datetime, context: dict[str, object]) -> None:
    _challenge_store[username] = {
        "challenge_type": challenge_type,
        "otp_hash": hash_token(otp),
        "expires_at": expires_at,
        "context": context,
    }


def _finalize_verified_login(db: Session, username: str, challenge_type: str) -> AuthResponse:
    challenge = _challenge_store.get(username)
    if not challenge or challenge.get("challenge_type") != challenge_type:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=f"No {challenge_type.upper()} challenge found")
    if challenge["expires_at"] < datetime.utcnow():
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=f"{challenge_type.upper()} expired")

    context = challenge["context"]
    user = db.query(User).filter(User.username == username).first()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

    fingerprint = str(context["device_fingerprint"])
    trusted_device = (
        db.query(TrustedDevice)
        .filter(TrustedDevice.user_id == user.id, TrustedDevice.fingerprint == fingerprint)
        .first()
    )
    if not trusted_device:
        db.add(
            TrustedDevice(
                user_id=user.id,
                fingerprint=fingerprint,
                browser=str(context["browser"]),
                operating_system=str(context["operating_system"]),
                device_type=str(context["device_type"]),
                country=str(context["country"]),
                timezone=str(context["timezone"]),
            )
        )
    else:
        trusted_device.last_seen_at = datetime.utcnow()

    user.failed_login_count = 0
    user.last_login_at = datetime.utcnow()
    db.add(
        LoginEvent(
            user_id=user.id,
            username=user.username,
            failed_login_count=0,
            successful_login_count=1,
            browser=str(context["browser"]),
            operating_system=str(context["operating_system"]),
            device_type=str(context["device_type"]),
            ip_address=str(context["ip_address"]),
            country=str(context["country"]),
            timezone=str(context["timezone"]),
            user_agent=str(context["user_agent"]),
            device_fingerprint=fingerprint,
            risk_score=int(context["risk_score"]),
            risk_level=str(context["risk_level"]),
            login_result="success",
            action_taken="allow",
        )
    )
    db.commit()
    _challenge_store.pop(username, None)

    token = create_access_token(subject=str(user.id))
    return AuthResponse(message=f"{challenge_type.upper()} verified", next_step=token)


@router.post("/register", response_model=AuthResponse)
def register(payload: UserCreate, db: Session = Depends(get_db)):
    existing = db.query(User).filter((User.username == payload.username) | (User.email == payload.email)).first()
    if existing:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Username or email already exists")
    user = User(
        username=payload.username,
        email=payload.email,
        full_name=payload.full_name,
        password_hash=hash_password(payload.password),
    )
    db.add(user)
    db.commit()
    return AuthResponse(message="Registration successful")


@router.post("/login", response_model=TokenResponse)
def login(payload: UserLogin, request: Request, db: Session = Depends(get_db)):
    now = datetime.utcnow()
    user = db.query(User).filter(User.username == payload.username).first()
    user_agent = payload.user_agent or request.headers.get("user-agent", "Unknown")
    browser = payload.browser or infer_browser(user_agent)
    operating_system = payload.operating_system or infer_os(user_agent)
    device_type = payload.device_type or infer_device_type(user_agent)
    ip_info = classify_ip(payload.ip_address)
    device_fingerprint = build_fingerprint(
        browser,
        payload.screen_resolution,
        operating_system,
        payload.language,
        payload.timezone,
        payload.canvas_fingerprint,
        str(payload.cookies_enabled),
    )

    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")

    if user.is_locked:
        raise HTTPException(status_code=status.HTTP_423_LOCKED, detail="Account temporarily locked")

    if not verify_password(payload.password, user.password_hash):
        user.failed_login_count += 1
        db.commit()
        alert_service = AlertService(db)
        alert_service.create_alert(
            user=user,
            alert_type="multiple_failed_logins",
            severity="high" if user.failed_login_count >= 5 else "medium",
            message=f"Failed login for {user.username}",
            source_ip=payload.ip_address,
            risk_score=min(100, 20 + user.failed_login_count * 10),
        )
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")

    trusted_device = (
        db.query(TrustedDevice)
        .filter(TrustedDevice.user_id == user.id, TrustedDevice.fingerprint == device_fingerprint)
        .first()
    )
    unknown_device = trusted_device is None

    recent_events = (
        db.query(LoginEvent)
        .filter(LoginEvent.user_id == user.id)
        .order_by(desc(LoginEvent.login_time))
        .limit(25)
        .all()
    )
    last_event = recent_events[0] if recent_events else None
    login_frequency = float(
        sum(1 for event in recent_events if event.login_time >= now - timedelta(minutes=15))
    )
    time_between_attempts = 60.0
    location_changes = 0
    browser_changes = 0
    device_changes = 0
    impossible_travel = payload.country.lower() not in {"india", "united states"}

    if last_event:
        delta_seconds = max(1.0, (now - last_event.login_time).total_seconds())
        time_between_attempts = min(delta_seconds, 600.0)
        location_changes = int((last_event.country or "").lower() != payload.country.lower())
        browser_changes = int((last_event.browser or "").lower() != browser.lower())
        device_changes = int((last_event.device_fingerprint or "") != device_fingerprint)
        # Fast country changes are a strong indicator of automated attacks.
        if location_changes and delta_seconds < 2 * 60 * 60:
            impossible_travel = True

    login_speed = max(0.2, min(2.0, time_between_attempts / 30.0))

    risk_outcome = evaluate_risk(
        failed_attempts=user.failed_login_count,
        login_frequency=login_frequency,
        device_changes=device_changes + (1 if unknown_device else 0),
        location_changes=location_changes,
        browser_changes=browser_changes,
        time_between_attempts=time_between_attempts,
        unknown_device=unknown_device,
        impossible_travel=impossible_travel,
        bot_detection=ip_info.classification in {"bot_network", "blacklisted", "vpn"},
        login_speed=login_speed,
        ip_reputation=ip_info,
    )

    model = get_model()
    ml_score, ml_details = model.predict_risk_score(
        {
            "failed_attempts": float(user.failed_login_count),
            "login_frequency": login_frequency,
            "device_changes": float(device_changes + (1 if unknown_device else 0)),
            "location_changes": float(location_changes),
            "browser_changes": float(browser_changes),
            "time_between_attempts": time_between_attempts,
        }
    )
    risk_factors = [*risk_outcome.factors, f"ml composite +{ml_score}"]
    combined_score = min(100, int(round(risk_outcome.risk_score * 0.65 + ml_score * 0.35)))
    if combined_score >= 80:
        user.is_locked = True
        action_taken = "block"
        login_result = "blocked"
    elif combined_score >= 61:
        action_taken = "mfa"
        login_result = "mfa_required"
    elif combined_score >= 31:
        action_taken = "captcha"
        login_result = "captcha_required"
    else:
        action_taken = "allow"
        login_result = "success"

    if action_taken == "allow":
        token = create_access_token(subject=str(user.id))
        user.failed_login_count = 0
        user.last_login_at = now
        if not trusted_device:
            db.add(
                TrustedDevice(
                    user_id=user.id,
                    fingerprint=device_fingerprint,
                    browser=browser,
                    operating_system=operating_system,
                    device_type=device_type,
                    country=payload.country,
                    timezone=payload.timezone,
                )
            )
        else:
            trusted_device.last_seen_at = now
        db.add(
            LoginEvent(
                user_id=user.id,
                username=user.username,
                failed_login_count=user.failed_login_count,
                successful_login_count=1,
                browser=browser,
                operating_system=operating_system,
                device_type=device_type,
                ip_address=payload.ip_address,
                country=payload.country,
                timezone=payload.timezone,
                user_agent=user_agent,
                device_fingerprint=device_fingerprint,
                risk_score=combined_score,
                risk_level="safe",
                login_result=login_result,
                action_taken=action_taken,
            )
        )
        db.commit()
        return TokenResponse(
            access_token=token,
            user_id=user.id,
            username=user.username,
            risk_score=combined_score,
            risk_level="safe",
            action_taken=action_taken,
            requires_mfa=False,
            requires_captcha=False,
            message="Login successful",
            risk_factors=risk_factors,
        )

    if action_taken == "captcha":
        otp = generate_otp()
        _store_challenge(
            user.username,
            "captcha",
            otp,
            datetime.utcnow() + timedelta(minutes=10),
            {
                "browser": browser,
                "operating_system": operating_system,
                "device_type": device_type,
                "ip_address": payload.ip_address,
                "country": payload.country,
                "timezone": payload.timezone,
                "user_agent": user_agent,
                "device_fingerprint": device_fingerprint,
                "risk_score": combined_score,
                "risk_level": "suspicious",
            },
        )
        AlertService(db).create_alert(
            user=user,
            alert_type="captcha_request",
            severity="medium",
            message=f"CAPTCHA required for {user.username}",
            source_ip=payload.ip_address,
            risk_score=combined_score,
        )
        db.add(
            LoginEvent(
                user_id=user.id,
                username=user.username,
                failed_login_count=user.failed_login_count,
                successful_login_count=0,
                browser=browser,
                operating_system=operating_system,
                device_type=device_type,
                ip_address=payload.ip_address,
                country=payload.country,
                timezone=payload.timezone,
                user_agent=user_agent,
                device_fingerprint=device_fingerprint,
                risk_score=combined_score,
                risk_level="suspicious",
                login_result=login_result,
                action_taken=action_taken,
            )
        )
        db.commit()
        return TokenResponse(
            access_token="",
            user_id=user.id,
            username=user.username,
            risk_score=combined_score,
            risk_level="suspicious",
            action_taken=action_taken,
            requires_mfa=False,
            requires_captcha=True,
            message="CAPTCHA required before login can continue",
            challenge_code=otp,
            risk_factors=risk_factors,
        )

    if action_taken == "mfa":
        otp = generate_otp()
        _store_challenge(
            user.username,
            "mfa",
            otp,
            datetime.utcnow() + timedelta(minutes=10),
            {
                "browser": browser,
                "operating_system": operating_system,
                "device_type": device_type,
                "ip_address": payload.ip_address,
                "country": payload.country,
                "timezone": payload.timezone,
                "user_agent": user_agent,
                "device_fingerprint": device_fingerprint,
                "risk_score": combined_score,
                "risk_level": "attack",
            },
        )
        AlertService(db).create_alert(
            user=user,
            alert_type="mfa_request",
            severity="medium",
            message=f"MFA required for {user.username}",
            source_ip=payload.ip_address,
            risk_score=combined_score,
        )
        db.add(
            LoginEvent(
                user_id=user.id,
                username=user.username,
                failed_login_count=user.failed_login_count,
                successful_login_count=0,
                browser=browser,
                operating_system=operating_system,
                device_type=device_type,
                ip_address=payload.ip_address,
                country=payload.country,
                timezone=payload.timezone,
                user_agent=user_agent,
                device_fingerprint=device_fingerprint,
                risk_score=combined_score,
                risk_level="attack",
                login_result=login_result,
                action_taken=action_taken,
            )
        )
        db.commit()
        return TokenResponse(
            access_token="",
            user_id=user.id,
            username=user.username,
            risk_score=combined_score,
            risk_level="attack",
            action_taken=action_taken,
            requires_mfa=True,
            requires_captcha=False,
            message="MFA required to complete login",
            challenge_code=otp,
            risk_factors=risk_factors,
        )

    user.is_locked = True
    AlertService(db).create_alert(
        user=user,
        alert_type="account_locked",
        severity="critical",
        message=f"Account locked for {user.username}",
        source_ip=payload.ip_address,
        risk_score=combined_score,
    )
    db.add(
        LoginEvent(
            user_id=user.id,
            username=user.username,
            failed_login_count=user.failed_login_count,
            successful_login_count=0,
            browser=browser,
            operating_system=operating_system,
            device_type=device_type,
            ip_address=payload.ip_address,
            country=payload.country,
            timezone=payload.timezone,
            user_agent=user_agent,
            device_fingerprint=device_fingerprint,
            risk_score=combined_score,
            risk_level="attack",
            login_result=login_result,
            action_taken=action_taken,
        )
    )
    db.commit()
    raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="High risk login blocked")


@router.post("/verify-captcha", response_model=AuthResponse)
def verify_captcha(payload: MFAVerifyRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.username == payload.username).first()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    otp_record = _otp_store.get(payload.username)
    if not otp_record or not otp_record.get("captcha"):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="No CAPTCHA challenge found")
    if otp_record["expires_at"] < datetime.utcnow():
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="CAPTCHA expired")
    if not secure_compare(hash_token(payload.otp), otp_record["otp_hash"]):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid CAPTCHA")
    token = create_access_token(subject=str(user.id))
    _otp_store.pop(payload.username, None)
    user.failed_login_count = 0
    user.last_login_at = datetime.utcnow()
    db.commit()
    return AuthResponse(message="CAPTCHA verified", next_step=token)


@router.post("/verify-mfa", response_model=AuthResponse)
def verify_mfa(payload: MFAVerifyRequest, db: Session = Depends(get_db)):
    otp_record = _challenge_store.get(payload.username)
    if not otp_record or otp_record.get("challenge_type") != "mfa":
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="No MFA challenge found")
    if otp_record["expires_at"] < datetime.utcnow():
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="OTP expired")
    if not secure_compare(hash_token(payload.otp), otp_record["otp_hash"]):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid OTP")
    return _finalize_verified_login(db, payload.username, "mfa")


@router.post("/verify-captcha", response_model=AuthResponse)
def verify_captcha(payload: MFAVerifyRequest, db: Session = Depends(get_db)):
    otp_record = _challenge_store.get(payload.username)
    if not otp_record or otp_record.get("challenge_type") != "captcha":
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="No CAPTCHA challenge found")
    if otp_record["expires_at"] < datetime.utcnow():
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="CAPTCHA expired")
    if not secure_compare(hash_token(payload.otp), otp_record["otp_hash"]):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid CAPTCHA")
    return _finalize_verified_login(db, payload.username, "captcha")


@router.post("/forgot-password", response_model=AuthResponse)
def forgot_password(payload: PasswordResetRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == payload.email).first()
    if not user:
        return AuthResponse(message="If the account exists, a reset link has been generated")
    token = generate_otp() + generate_otp()
    user.reset_token_hash = hash_token(token)
    user.reset_token_expires_at = datetime.utcnow() + timedelta(minutes=30)
    db.commit()
    preview = f"https://app.local/reset-password?email={user.email}&token={token[:6]}..."
    return AuthResponse(message="Reset token generated", email_preview=preview)


@router.post("/reset-password", response_model=AuthResponse)
def reset_password(payload: PasswordResetConfirm, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == payload.email).first()
    if not user or not user.reset_token_hash:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid reset request")
    if user.reset_token_expires_at and user.reset_token_expires_at < datetime.utcnow():
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Reset token expired")
    if not secure_compare(hash_token(payload.token), user.reset_token_hash):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid reset token")
    user.password_hash = hash_password(payload.new_password)
    user.reset_token_hash = None
    user.reset_token_expires_at = None
    db.commit()
    return AuthResponse(message="Password updated successfully")


@router.get("/me", response_model=MeResponse)
def me(db: Session = Depends(get_db)):
    user = db.query(User).order_by(User.id.asc()).first()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="No users found")
    return MeResponse(
        id=user.id,
        username=user.username,
        email=user.email,
        full_name=user.full_name,
        is_active=user.is_active,
        is_locked=user.is_locked,
        last_login_at=user.last_login_at,
    )
