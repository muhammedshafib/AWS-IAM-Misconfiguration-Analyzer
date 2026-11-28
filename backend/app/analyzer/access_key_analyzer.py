from datetime import datetime, timezone, timedelta


OLD_KEY_DAYS = 90
UNUSED_KEY_DAYS = 90


def _parse_date(value):
    if not value:
        return None

    if isinstance(value, datetime):
        return value.replace(tzinfo=value.tzinfo or timezone.utc)

    try:
        parsed = datetime.fromisoformat(
            str(value).replace("Z", "+00:00")
        )
        return parsed.replace(
            tzinfo=parsed.tzinfo or timezone.utc
        )
    except (ValueError, TypeError):
        return None


def analyze_access_keys(access_keys: list[dict]) -> list[dict]:
    findings = []
    now = datetime.now(timezone.utc)

    for key in access_keys:
        username = key.get("user_name", "Unknown")
        key_id = key.get("access_key_id", "Unknown")
        created = _parse_date(key.get("create_date"))
        last_used = _parse_date(key.get("last_used_date"))

        if str(key.get("status", "")).lower() != "active":
            continue

        # 1. Old active key
        if created and now - created > timedelta(days=OLD_KEY_DAYS):
            findings.append({
                "check_id": "old_access_key",
                "title": "Active access key is older than 90 days",
                "severity": "medium",
                "resource_type": "access_key",
                "resource_name": f"{username} / {key_id}",
                "resource_arn": None,
                "description": (
                    "The active access key has exceeded the configured "
                    "90-day age threshold."
                ),
                "evidence": {
                    "user_name": username,
                    "access_key_id": key_id,
                    "create_date": created.isoformat(),
                    "age_days": (now - created).days,
                    "threshold_days": OLD_KEY_DAYS,
                },
                "recommendation": (
                    "Confirm whether the key is still required. Rotate "
                    "active keys using a planned process and verify the "
                    "replacement before deactivating the old key."
                ),
                "status": "open",
            })

        # 2. Never-used or old-use active key
        if last_used is None:
            findings.append({
                "check_id": "unused_access_key",
                "title": "Active access key has no recorded last use",
                "severity": "medium",
                "resource_type": "access_key",
                "resource_name": f"{username} / {key_id}",
                "description": (
                    "AWS returned no last-used date for this access key. "
                    "It may be unused, but the usage history should be "
                    "checked before taking action."
                ),
                "evidence": {
                    "user_name": username,
                    "access_key_id": key_id,
                    "last_used_date": None,
                },
                "recommendation": (
                    "Check with the key owner and application team. "
                    "Deactivate the key only after confirming it is unused."
                ),
                "status": "open",
            })

        elif now - last_used > timedelta(days=UNUSED_KEY_DAYS):
            findings.append({
                "check_id": "unused_access_key",
                "title": "Active access key has not been used recently",
                "severity": "medium",
                "resource_type": "access_key",
                "resource_name": f"{username} / {key_id}",
                "description": (
                    "The last recorded use of this active key is older "
                    "than the configured 90-day threshold."
                ),
                "evidence": {
                    "user_name": username,
                    "access_key_id": key_id,
                    "last_used_date": last_used.isoformat(),
                    "days_since_last_use": (now - last_used).days,
                },
                "recommendation": (
                    "Verify application dependencies and deactivate "
                    "the key if it is no longer required."
                ),
                "status": "open",
            })

    return findings