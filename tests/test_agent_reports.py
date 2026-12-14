from pathlib import Path

AGENTS = sorted((Path(__file__).resolve().parents[1] / "agents").glob("*.md"))


def test_every_agent_report_ends_with_evidence_and_not_verified() -> None:
    """A report with no evidence or gaps section gets relayed on trust."""
    assert AGENTS
    for path in AGENTS:
        text = path.read_text()
        for heading in ("### Evidence", "### Not verified"):
            assert heading in text, f"{path.name}: add '{heading}' (see the Report tail section)"
