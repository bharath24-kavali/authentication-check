from dataclasses import dataclass

from app.services.ip_reputation import IPReputationResult


@dataclass(frozen=True)
class RiskOutcome:
    risk_score: int
    risk_level: str
    recommendation: str
    action_taken: str
    factors: list[str]


def clamp_score(score: int) -> int:
    return max(0, min(100, score))


def level_from_score(score: int) -> str:
    if score <= 30:
        return "safe"
    if score <= 60:
        return "suspicious"
    return "attack"


def action_from_score(score: int) -> tuple[str, str]:
    if score <= 30:
        return "allow", "Allow login"
    if score <= 60:
        return "captcha", "Show CAPTCHA"
    if score <= 80:
        return "mfa", "Require MFA"
    return "block", "Block login and lock account"


def evaluate_risk(
    *,
    failed_attempts: int,
    login_frequency: float,
    device_changes: int,
    location_changes: int,
    browser_changes: int,
    time_between_attempts: float,
    unknown_device: bool,
    impossible_travel: bool,
    bot_detection: bool,
    login_speed: float,
    ip_reputation: IPReputationResult,
) -> RiskOutcome:
    score = 0
    factors: list[str] = []

    if failed_attempts:
        points = min(30, failed_attempts * 6)
        score += points
        factors.append(f"failed attempts +{points}")
    if login_frequency > 5:
        points = min(15, int(login_frequency * 2))
        score += points
        factors.append(f"high login frequency +{points}")
    if device_changes:
        points = min(15, device_changes * 5)
        score += points
        factors.append(f"device changes +{points}")
    if location_changes:
        points = min(15, location_changes * 5)
        score += points
        factors.append(f"location changes +{points}")
    if browser_changes:
        points = min(10, browser_changes * 4)
        score += points
        factors.append(f"browser changes +{points}")
    if time_between_attempts < 8:
        score += 10
        factors.append("rapid retries +10")
    if unknown_device:
        score += 15
        factors.append("unknown device +15")
    if impossible_travel:
        score += 20
        factors.append("impossible travel +20")
    if bot_detection:
        score += 20
        factors.append("bot pattern +20")
    if login_speed < 0.75:
        score += 10
        factors.append("abnormal login speed +10")

    score += ip_reputation.score
    if ip_reputation.score:
        factors.append(f"ip reputation {ip_reputation.classification} +{ip_reputation.score}")

    score = clamp_score(score)
    risk_level = level_from_score(score)
    action_taken, recommendation = action_from_score(score)
    return RiskOutcome(score, risk_level, recommendation, action_taken, factors)
