from datetime import datetime

from pydantic import BaseModel, EmailStr, Field


class UserCreate(BaseModel):
    username: str = Field(min_length=3, max_length=128)
    email: EmailStr
    full_name: str = Field(min_length=2, max_length=255)
    password: str = Field(min_length=8, max_length=128)


class UserLogin(BaseModel):
    username: str = Field(min_length=3, max_length=128)
    password: str = Field(min_length=8, max_length=128)
    ip_address: str = Field(default="127.0.0.1")
    browser: str = Field(default="Unknown")
    operating_system: str = Field(default="Unknown")
    device_type: str = Field(default="desktop")
    country: str = Field(default="Unknown")
    timezone: str = Field(default="UTC")
    user_agent: str = Field(default="Unknown")
    screen_resolution: str = Field(default="1920x1080")
    language: str = Field(default="en-US")
    canvas_fingerprint: str = Field(default="canvas")
    cookies_enabled: bool = True
    captcha_id: str = Field(default="")
    captcha_answer: str = Field(default="")


class PasswordResetRequest(BaseModel):
    email: EmailStr


class PasswordResetConfirm(BaseModel):
    email: EmailStr
    token: str
    new_password: str = Field(min_length=8, max_length=128)


class MFAVerifyRequest(BaseModel):
    username: str
    otp: str = Field(min_length=6, max_length=6)


class CaptchaVerifyRequest(BaseModel):
    username: str
    captcha_id: str
    captcha_answer: str = Field(min_length=1, max_length=32)


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user_id: int
    username: str
    risk_score: int = 0
    risk_level: str = "safe"
    action_taken: str = "allow"
    requires_mfa: bool = False
    requires_captcha: bool = False
    message: str = ""
    challenge_code: str | None = None
    risk_factors: list[str] = Field(default_factory=list)


class AuthResponse(BaseModel):
    message: str
    email_preview: str | None = None
    next_step: str | None = None
    challenge_code: str | None = None


class CaptchaResponse(BaseModel):
    challenge_id: str
    captcha_image: str


class CaptchaValidateRequest(BaseModel):
    challenge_id: str
    answer: str


class CaptchaValidateResponse(BaseModel):
    valid: bool
    message: str


class MeResponse(BaseModel):
    id: int
    username: str
    email: EmailStr
    full_name: str
    is_active: bool
    is_locked: bool
    last_login_at: datetime | None = None
