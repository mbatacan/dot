#!/usr/bin/env python3
"""Compute how many seconds remain until a rate-limit / usage-limit reset,
from whatever signal is available: a plain duration ("45m", "1h30m"), an
HTTP `Retry-After` header value (delta-seconds or an HTTP-date), or an ISO
8601 timestamp. Pure parsing/arithmetic — the actual waiting happens via the
Monitor tool, not here.
"""

import argparse
import re
from datetime import UTC, datetime
from email.utils import parsedate_to_datetime

DURATION_PATTERN = re.compile(r"(?:(?P<hours>\d+)h)?(?:(?P<minutes>\d+)m)?(?:(?P<seconds>\d+)s)?$")


def parse_duration(text: str) -> int:
    """Parse a duration string like '45m', '1h30m', or '90s' into seconds.

    Args:
        text: A duration string using h/m/s suffixes (any subset, in order).

    Returns:
        The duration in whole seconds.

    Raises:
        ValueError: If the string doesn't match the h/m/s pattern or is empty.
    """
    match = DURATION_PATTERN.fullmatch(text.strip())
    if not match or not any(match.groups()):
        raise ValueError(f"Could not parse duration: '{text}' (expected e.g. '45m', '1h30m')")
    parts = {k: int(v) for k, v in match.groupdict(default="0").items()}
    return parts["hours"] * 3600 + parts["minutes"] * 60 + parts["seconds"]


def parse_retry_after(value: str, now: datetime | None = None) -> int:
    """Parse an HTTP `Retry-After` header value into seconds from now.

    Args:
        value: Either delta-seconds ("120") or an HTTP-date
            ("Wed, 21 Oct 2026 07:28:00 GMT").
        now: Current time (UTC); defaults to `datetime.now(timezone.utc)`.
            Exposed for testing.

    Returns:
        Seconds from `now` until the retry time. Clamped to 0 if in the past.

    Raises:
        ValueError: If the value is neither a valid integer nor an HTTP-date.
    """
    now = now or datetime.now(UTC)
    value = value.strip()
    if value.isdigit():
        return int(value)
    try:
        target = parsedate_to_datetime(value)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"Could not parse Retry-After value: '{value}'") from exc
    if target.tzinfo is None:
        target = target.replace(tzinfo=UTC)
    return max(0, int((target - now).total_seconds()))


def seconds_until(target_iso: str, now: datetime | None = None) -> int:
    """Compute seconds from now until an ISO 8601 timestamp.

    Args:
        target_iso: An ISO 8601 timestamp (e.g. '2026-09-16T18:00:00+00:00').
        now: Current time (UTC); defaults to `datetime.now(timezone.utc)`.
            Exposed for testing.

    Returns:
        Seconds from `now` until the target. Clamped to 0 if in the past.

    Raises:
        ValueError: If `target_iso` isn't a valid ISO 8601 timestamp.
    """
    now = now or datetime.now(UTC)
    try:
        target = datetime.fromisoformat(target_iso)
    except ValueError as exc:
        raise ValueError(f"Could not parse ISO timestamp: '{target_iso}'") from exc
    if target.tzinfo is None:
        target = target.replace(tzinfo=UTC)
    return max(0, int((target - now).total_seconds()))


def main() -> None:
    """Parse CLI args and print the computed wait in seconds."""
    parser = argparse.ArgumentParser()
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--duration", help="e.g. '45m', '1h30m', '90s'")
    group.add_argument("--retry-after", help="HTTP Retry-After header value")
    group.add_argument("--until", help="ISO 8601 timestamp to wait until")
    parser.add_argument(
        "--buffer", type=int, default=15, help="Extra seconds added so the wait doesn't undershoot"
    )
    args = parser.parse_args()

    if args.duration:
        seconds = parse_duration(args.duration)
    elif args.retry_after:
        seconds = parse_retry_after(args.retry_after)
    else:
        seconds = seconds_until(args.until)

    print(seconds + args.buffer)


if __name__ == "__main__":
    main()
