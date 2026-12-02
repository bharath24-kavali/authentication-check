# REST API Documentation

Base URL: `/api`

## Authentication

### `POST /auth/register`
Registers a new user.

Request body:

```json
{
  "username": "alice",
  "email": "alice@example.com",
  "full_name": "Alice Smith",
  "password": "StrongPass@123"
}
```

### `POST /auth/login`
Evaluates login risk and either allows access or triggers CAPTCHA/MFA/blocking.
The visual CAPTCHA is required only when the risk engine returns `requires_captcha: true`.

Request body:

```json
{
  "username": "admin",
  "password": "Admin@12345",
  "ip_address": "10.0.0.15",
  "browser": "Chrome",
  "operating_system": "Windows",
  "device_type": "desktop",
  "country": "India",
  "timezone": "UTC+05:30",
  "user_agent": "Mozilla/5.0 Chrome",
  "screen_resolution": "1920x1080",
  "language": "en-US",
  "canvas_fingerprint": "seeded-canvas",
  "cookies_enabled": true
}
```

### `POST /auth/verify-mfa`
Verifies the OTP challenge.

### `POST /auth/verify-captcha`
Completes a CAPTCHA challenge returned by `/auth/login`.

Request body:

```json
{
  "username": "admin",
  "captcha_id": "challenge-id-from-/auth/captcha/generate",
  "captcha_answer": "42"
}
```

### `GET /auth/captcha/generate`
Returns a visual math CAPTCHA challenge with its `challenge_id`.

### `POST /auth/forgot-password`
Creates a password reset token.

### `POST /auth/reset-password`
Updates the password after token validation.

### `GET /auth/me`
Returns the first user record for demo purposes.

## Security

### `POST /security/assess-risk`
Runs the risk engine directly.

### `GET /security/dashboard/summary`
Returns dashboard metrics and QRadar status.

### `GET /security/dashboard/timeline`
Returns risk values over time.

### `GET /security/dashboard/activity`
Returns recent login events.

### `GET /security/dashboard/distribution`
Returns safe/suspicious/attack distribution.

### `GET /security/dashboard/browsers`
Returns browser usage statistics.

### `GET /security/dashboard/countries`
Returns country login activity.

### `GET /security/dashboard/heatmap`
Returns country and risk-level frequency data.

### `GET /security/dashboard/alerts`
Returns recent security alerts.

### `GET /security/dashboard/statistics`
Returns device and browser totals.

### `GET /security/dashboard/model-status`
Returns ML model artifact state.

### `POST /security/chatbot`
Simulated Watson Assistant security Q&A.

## Dashboard

### `GET /dashboard/overview`
Returns simple operational totals.
