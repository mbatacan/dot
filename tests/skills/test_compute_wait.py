from datetime import UTC, datetime

import pytest
from compute_wait import parse_duration, parse_retry_after, seconds_until

NOW = datetime(2026, 9, 16, 12, 0, 0, tzinfo=UTC)


def test_parse_duration_minutes():
    assert parse_duration("45m") == 45 * 60


def test_parse_duration_hours_and_minutes():
    assert parse_duration("1h30m") == 90 * 60


def test_parse_duration_seconds_only():
    assert parse_duration("90s") == 90


def test_parse_duration_invalid_raises():
    with pytest.raises(ValueError, match="Could not parse duration"):
        parse_duration("banana")


def test_parse_retry_after_delta_seconds():
    assert parse_retry_after("120", now=NOW) == 120


def test_parse_retry_after_http_date():
    seconds = parse_retry_after("Wed, 16 Sep 2026 12:05:00 GMT", now=NOW)
    assert seconds == 300


def test_parse_retry_after_past_date_clamps_to_zero():
    seconds = parse_retry_after("Wed, 16 Sep 2026 11:00:00 GMT", now=NOW)
    assert seconds == 0


def test_parse_retry_after_invalid_raises():
    with pytest.raises(ValueError, match="Could not parse Retry-After"):
        parse_retry_after("not-a-date-or-number", now=NOW)


def test_seconds_until_future_timestamp():
    assert seconds_until("2026-09-16T12:10:00+00:00", now=NOW) == 600


def test_seconds_until_past_timestamp_clamps_to_zero():
    assert seconds_until("2026-09-16T10:00:00+00:00", now=NOW) == 0


def test_seconds_until_naive_timestamp_assumed_utc():
    assert seconds_until("2026-09-16T12:10:00", now=NOW) == 600


def test_seconds_until_invalid_raises():
    with pytest.raises(ValueError, match="Could not parse ISO timestamp"):
        seconds_until("not-a-timestamp", now=NOW)
