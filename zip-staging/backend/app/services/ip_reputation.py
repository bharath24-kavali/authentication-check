from dataclasses import dataclass


@dataclass(frozen=True)
class IPReputationResult:
    classification: str
    score: int
    reason: str


def classify_ip(ip_address: str) -> IPReputationResult:
    lowered = ip_address.lower()
    if lowered.endswith((".13", ".66", ".99")):
        return IPReputationResult("blacklisted", 90, "known bad pattern")
    if lowered.startswith(("45.", "94.", "104.")):
        return IPReputationResult("bot_network", 75, "bot-like address range")
    if any(token in lowered for token in ("vpn", "tor", "proxy")):
        return IPReputationResult("vpn", 60, "anonymous network marker")
    if lowered.startswith(("10.", "192.168.", "172.16.")):
        return IPReputationResult("safe", 0, "private network")
    if lowered.startswith(("185.", "198.", "203.")):
        return IPReputationResult("suspicious", 35, "hosting or proxy-like range")
    return IPReputationResult("safe", 10, "normal reputation")
