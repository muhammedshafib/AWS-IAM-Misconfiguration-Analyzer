SEVERITY_LEVELS = {
    "critical": 5,
    "high": 4,
    "medium": 3,
    "low": 2,
    "informational": 1,
}


def normalize_severity(severity: str) -> str:
    value = severity.lower().strip()

    if value not in SEVERITY_LEVELS:
        return "informational"

    return value


def severity_rank(severity: str) -> int:
    return SEVERITY_LEVELS.get(
        normalize_severity(severity),
        1
    )