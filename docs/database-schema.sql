CREATE TABLE users (
    id INTEGER PRIMARY KEY,
    username VARCHAR(128) NOT NULL UNIQUE,
    email VARCHAR(255) NOT NULL UNIQUE,
    full_name VARCHAR(255) NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    is_active BOOLEAN NOT NULL DEFAULT 1,
    is_locked BOOLEAN NOT NULL DEFAULT 0,
    failed_login_count INTEGER NOT NULL DEFAULT 0,
    mfa_enabled BOOLEAN NOT NULL DEFAULT 1,
    reset_token_hash VARCHAR(255),
    reset_token_expires_at TIMESTAMP,
    created_at TIMESTAMP NOT NULL,
    last_login_at TIMESTAMP
);

CREATE TABLE trusted_devices (
    id INTEGER PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id),
    fingerprint VARCHAR(255) NOT NULL,
    browser VARCHAR(128) NOT NULL,
    operating_system VARCHAR(128) NOT NULL,
    device_type VARCHAR(64) NOT NULL,
    country VARCHAR(128) NOT NULL,
    timezone VARCHAR(128) NOT NULL,
    first_seen_at TIMESTAMP NOT NULL,
    last_seen_at TIMESTAMP NOT NULL,
    is_trusted BOOLEAN NOT NULL DEFAULT 1
);

CREATE TABLE login_events (
    id INTEGER PRIMARY KEY,
    user_id INTEGER REFERENCES users(id),
    username VARCHAR(128) NOT NULL,
    login_time TIMESTAMP NOT NULL,
    failed_login_count INTEGER NOT NULL DEFAULT 0,
    successful_login_count INTEGER NOT NULL DEFAULT 0,
    browser VARCHAR(128) NOT NULL,
    operating_system VARCHAR(128) NOT NULL,
    device_type VARCHAR(64) NOT NULL,
    ip_address VARCHAR(64) NOT NULL,
    country VARCHAR(128) NOT NULL,
    timezone VARCHAR(128) NOT NULL,
    user_agent TEXT NOT NULL,
    device_fingerprint VARCHAR(255) NOT NULL,
    risk_score INTEGER NOT NULL DEFAULT 0,
    risk_level VARCHAR(32) NOT NULL DEFAULT 'safe',
    login_result VARCHAR(64) NOT NULL DEFAULT 'pending',
    action_taken VARCHAR(64) NOT NULL DEFAULT 'none'
);

CREATE TABLE alerts (
    id INTEGER PRIMARY KEY,
    user_id INTEGER REFERENCES users(id),
    alert_type VARCHAR(64) NOT NULL,
    severity VARCHAR(32) NOT NULL,
    message VARCHAR(255) NOT NULL,
    created_at TIMESTAMP NOT NULL,
    is_read BOOLEAN NOT NULL DEFAULT 0,
    source_ip VARCHAR(64),
    risk_score INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE security_events (
    id INTEGER PRIMARY KEY,
    event_type VARCHAR(64) NOT NULL,
    payload TEXT NOT NULL,
    created_at TIMESTAMP NOT NULL,
    source VARCHAR(64) NOT NULL DEFAULT 'application'
);
