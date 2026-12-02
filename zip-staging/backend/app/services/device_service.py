import hashlib


def infer_browser(user_agent: str) -> str:
    lowered = user_agent.lower()
    if "chrome" in lowered and "edg" not in lowered:
        return "Chrome"
    if "edg" in lowered:
        return "Edge"
    if "firefox" in lowered:
        return "Firefox"
    if "safari" in lowered and "chrome" not in lowered:
        return "Safari"
    return "Unknown"


def infer_os(user_agent: str) -> str:
    lowered = user_agent.lower()
    if "windows" in lowered:
        return "Windows"
    if "mac os" in lowered or "macintosh" in lowered:
        return "macOS"
    if "linux" in lowered:
        return "Linux"
    if "android" in lowered:
        return "Android"
    if "iphone" in lowered or "ios" in lowered:
        return "iOS"
    return "Unknown"


def infer_device_type(user_agent: str) -> str:
    lowered = user_agent.lower()
    if "mobile" in lowered or "android" in lowered or "iphone" in lowered:
        return "mobile"
    if "tablet" in lowered or "ipad" in lowered:
        return "tablet"
    return "desktop"


def build_fingerprint(*parts: str) -> str:
    digest = hashlib.sha256("|".join(parts).encode("utf-8")).hexdigest()
    return digest[:32]
