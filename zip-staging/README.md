# Credential Stuffing Prevention System

A full-stack cybersecurity dashboard that simulates enterprise login defense for banking and e-commerce workflows. The system combines FastAPI, React, Tailwind CSS, SQLAlchemy, JWT, bcrypt, device fingerprinting, IP reputation scoring, a risk engine, ML-based attack detection, CAPTCHA orchestration, MFA, alerting, audit logs, and IBM integration simulations.

## Features

- User registration, login, password reset, JWT sessions, bcrypt hashing
- Login monitoring with browser, OS, device, IP, country, timezone, and user-agent tracking
- Device fingerprinting and trusted device storage
- IP reputation classification for safe, suspicious, VPN, TOR, blacklisted, and bot-network style traffic
- Risk scoring with rule-based and ML-based evaluation
- CAPTCHA and MFA escalation based on risk tier
- Admin dashboard with metrics, charts, alerts, activity feed, and simulated QRadar status
- Watson Assistant style chatbot responses for security queries
- SQL injection, XSS, CSRF, and brute-force mitigation patterns built into the implementation

## Tech Stack

- Frontend: React, Vite, Tailwind CSS, Axios, React Router, Recharts
- Backend: FastAPI, SQLAlchemy, pandas, scikit-learn, JWT, bcrypt
- Database: IBM Db2 preferred, with SQLAlchemy-compatible fallback for local development

## Project Structure

- `backend/` FastAPI application, models, services, and API routes
- `frontend/` React dashboard UI
- `docs/` API and schema documentation
- `sample-data/` seed files and attack-log examples

## Local Setup

### 1. Backend

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### 2. Frontend

```bash
cd frontend
npm install
copy .env.example .env
npm run dev
```

### 3. Database

Set `DATABASE_URL` in `backend/.env`.

For local testing, SQLite works out of the box:

```ini
DATABASE_URL=sqlite:///./credential_security.db
```

For IBM Db2, use a SQLAlchemy-compatible connection string for your Db2 deployment.

## API Endpoints

See `docs/API.md` for the REST reference.

## Database Schema

See `docs/database-schema.sql` for the logical schema.

## Sample Credentials

These are seeded on startup:

- `admin / Admin@12345`
- `john / Password@123`
- `sara / Password@123`

## IBM Integration Notes

- IBM Cloud deployment is simulated through environment-driven configuration.
- IBM Cloud Object Storage can be used for log archival by adapting the alert and audit log writer.
- IBM QRadar forwarding is represented by the dashboard status and alert forwarding simulation.
- IBM Watson Assistant behavior is represented by the chatbot endpoint.

## Security Notes

- Passwords are hashed with bcrypt.
- JWT access tokens are generated for authenticated sessions.
- Input validation is handled through Pydantic schemas.
- The risk engine combines deterministic scoring with a trained ML model.
- Rate limiting middleware is included to support brute-force control.

## Next Steps

1. Replace the simulated IBM integrations with real service credentials.
2. Point `DATABASE_URL` to a Db2 instance.
3. Add production-grade OTP delivery, email service, and report export.
