"""Server-side visual CAPTCHA generator and validator.

Generates math-based CAPTCHA challenges rendered as noisy SVG images.
Challenges are stored in-memory with TTL expiry.
"""

import hashlib
import math
import random
import secrets
import string
import time
from dataclasses import dataclass, field


@dataclass
class CaptchaChallenge:
    challenge_id: str
    answer: str
    created_at: float
    ttl: float = 300.0  # 5 minutes

    @property
    def is_expired(self) -> bool:
        return time.time() - self.created_at > self.ttl


class CaptchaService:
    """Generates and validates visual CAPTCHA challenges."""

    def __init__(self, ttl: float = 300.0, max_store_size: int = 10000):
        self._store: dict[str, CaptchaChallenge] = {}
        self._ttl = ttl
        self._max_store_size = max_store_size

    def _cleanup_expired(self) -> None:
        now = time.time()
        expired_keys = [k for k, v in self._store.items() if now - v.created_at > v.ttl]
        for key in expired_keys:
            self._store.pop(key, None)

    def _generate_math_problem(self) -> tuple[str, str]:
        """Generate a random math problem and its answer."""
        problem_type = random.choice(["add", "subtract", "multiply"])
        if problem_type == "add":
            a, b = random.randint(1, 50), random.randint(1, 50)
            return f"{a} + {b}", str(a + b)
        elif problem_type == "subtract":
            a = random.randint(10, 60)
            b = random.randint(1, a)
            return f"{a} - {b}", str(a - b)
        else:
            a, b = random.randint(2, 12), random.randint(2, 9)
            return f"{a} × {b}", str(a * b)

    def _render_svg(self, text: str, width: int = 220, height: int = 70) -> str:
        """Render text as a noisy SVG image to prevent OCR."""
        lines = []
        lines.append(
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">'
        )

        # Dark background
        lines.append(f'<rect width="{width}" height="{height}" fill="#0f172a" rx="12"/>')

        # Random noise lines
        for _ in range(6):
            x1, y1 = random.randint(0, width), random.randint(0, height)
            x2, y2 = random.randint(0, width), random.randint(0, height)
            color = random.choice(["#1e3a5f", "#1a3350", "#243b55", "#1e293b"])
            lines.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{color}" stroke-width="1.5"/>')

        # Random noise dots
        for _ in range(30):
            cx, cy = random.randint(5, width - 5), random.randint(5, height - 5)
            r = random.uniform(1, 2.5)
            color = random.choice(["#334155", "#475569", "#1e3a5f"])
            lines.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{color}"/>')

        # Render each character with slight random rotation and offset
        char_width = width / (len(text) + 2)
        for i, char in enumerate(text):
            x = int(char_width * (i + 1))
            y = height // 2 + random.randint(-6, 6)
            angle = random.randint(-18, 18)
            font_size = random.randint(24, 32)
            color = random.choice(["#22d3ee", "#34d399", "#38bdf8", "#a78bfa", "#f0abfc"])
            lines.append(
                f'<text x="{x}" y="{y}" font-family="monospace" font-size="{font_size}" '
                f'fill="{color}" font-weight="bold" text-anchor="middle" dominant-baseline="central" '
                f'transform="rotate({angle},{x},{y})">{char}</text>'
            )

        # Wavy distortion lines over the text
        for _ in range(2):
            points = []
            y_base = random.randint(20, height - 20)
            for x in range(0, width, 8):
                y_offset = int(6 * math.sin(x / 15.0 + random.random() * 3))
                points.append(f"{x},{y_base + y_offset}")
            color = random.choice(["#0ea5e9", "#10b981", "#8b5cf6"])
            lines.append(f'<polyline points="{" ".join(points)}" fill="none" stroke="{color}" stroke-width="1" opacity="0.4"/>')

        lines.append("</svg>")
        return "".join(lines)

    def generate(self) -> tuple[str, str]:
        """Generate a CAPTCHA challenge.

        Returns:
            Tuple of (challenge_id, svg_image_string)
        """
        self._cleanup_expired()

        # Evict oldest if store is full
        if len(self._store) >= self._max_store_size:
            oldest_key = min(self._store, key=lambda k: self._store[k].created_at)
            self._store.pop(oldest_key, None)

        problem_text, answer = self._generate_math_problem()
        challenge_id = secrets.token_urlsafe(32)
        svg = self._render_svg(problem_text)

        self._store[challenge_id] = CaptchaChallenge(
            challenge_id=challenge_id,
            answer=answer,
            created_at=time.time(),
            ttl=self._ttl,
        )

        return challenge_id, svg

    def validate(self, challenge_id: str, user_answer: str) -> bool:
        """Validate a CAPTCHA answer. Each challenge can only be validated once."""
        challenge = self._store.pop(challenge_id, None)
        if challenge is None:
            return False
        if challenge.is_expired:
            return False
        return challenge.answer.strip() == user_answer.strip()


# Singleton instance
_captcha_service: CaptchaService | None = None


def get_captcha_service() -> CaptchaService:
    global _captcha_service
    if _captcha_service is None:
        _captcha_service = CaptchaService()
    return _captcha_service

