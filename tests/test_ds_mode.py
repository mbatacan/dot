import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MODE = ROOT / "skills" / "ds-mode"
PLAYBOOKS = "skills/ds-mode/references/playbooks/"
GUIDES = "skills/ds-mode/references/"
GUIDE_FOLDERS = ("problems", "data", "stats", "engineering")
NO_GUIDE = "no guide yet"
DS_PLAYBOOKS = (
    "ds-project data-prep features deploy monitor-drift analysis-readout forecast experiment "
    "model-hillclimb eval"
).split()


def pb(name: str) -> str:
    return f"{PLAYBOOKS}{name}.md"


# (a problem in plain words, cue words found in the problem and in exactly one index row, the
# file that row must name or NO_GUIDE)
SAMPLES = [
    (
        "I have an idea to test; take it from question to result",
        ("idea to test",),
        pb("ds-project"),
    ),
    ("I do not trust this table yet", ("do not trust",), pb("data-prep")),
    ("Features that are known at prediction time", ("known at prediction",), pb("features")),
    ("I have a trained model and want to ship it", ("trained model", "ship"), pb("deploy")),
    ("My score moved after new data arrived", ("moved after new data",), pb("monitor-drift")),
    (
        "Which detector for a score that moved after new data",
        ("moved after new data",),
        "skills/drift-check/references/detector-selection.md",
    ),
    ("I want a finding other people can act on", ("finding", "act on"), pb("analysis-readout")),
    ("Forecast a value with stuck readings", ("stuck readings",), pb("forecast")),
    (
        "The sensor has stuck readings and odd codes",
        ("stuck readings",),
        "skills/forecast/references/sensors.md",
    ),
    ("Did the flow change conversion? Plan an a/b test", ("a/b test",), pb("experiment")),
    (
        "A change already made last month: did it cause the result",
        ("already made",),
        "skills/experiment/references/without-randomizing.md",
    ),
    ("A model and a metric i want higher", ("metric i want higher",), pb("model-hillclimb")),
    ("A model and no way to score it", ("no way to score",), pb("eval")),
    (
        "Two models with scores: is one better",
        ("two models", "better"),
        "skills/stat-test/references/test-selection.md",
    ),
    (
        "A forecast to test on past dates",
        ("forecast to test",),
        "skills/forecast/references/backtest.md",
    ),
    (
        "Probabilities from a classifier: can they be trusted",
        ("probabilities", "trusted"),
        "skills/model-eval/references/calibration.md",
    ),
    (
        "Columns with missing values",
        ("missing values",),
        "skills/feature-engineering/references/missing-values.md",
    ),
    (
        "My live score is below the offline score",
        ("live score",),
        "skills/ds-ml-planning/references/validation.md",
    ),
    (
        "A model and a number to report",
        ("number to report",),
        "skills/model-eval/references/metric-checklist.md",
    ),
    ("Many runs in MLflow: which one to keep", ("many runs",), "skills/mlflow-compare/SKILL.md"),
    (
        "A tabular problem and no idea what to try",
        ("no idea what to try",),
        "skills/model-toolbelt/SKILL.md",
    ),
    ("A model that gave an answer: why", ("gave an answer",), "skills/explain-model/SKILL.md"),
    (
        "A method that worked: add it as a guide",
        ("add it as a guide",),
        GUIDES + "guide-template.md",
    ),
    ("Sensor readings and known failures: alert before the next", ("known failures",), NO_GUIDE),
    ("Equipment that wears: how long until service", ("wears",), NO_GUIDE),
    ("Raw waveforms from a vibration sensor", ("waveforms",), NO_GUIDE),
    ("A production process measured over time", ("production process",), NO_GUIDE),
    ("Noisy sensors and a hidden state", ("hidden state",), NO_GUIDE),
    ("A plant or machine to control", ("plant or machine",), NO_GUIDE),
    ("Users and items: a recommender", ("users and items",), NO_GUIDE),
]


def index_rows() -> list[tuple[str, str]]:
    """Return (I have + I want, Open) for each index table row."""
    rows = []
    for line in (MODE / "SKILL.md").read_text().splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if line.startswith("|") and len(cells) == 3 and cells[0] not in ("I have", "---"):
            rows.append((f"{cells[0]} {cells[1]}".lower(), cells[2]))
    return rows


def named_paths(text: str) -> set[str]:
    return set(re.findall(r"`(skills/[^`]+)`", text))


def test_sample_problems_reach_the_files_the_index_names() -> None:
    assert len(SAMPLES) >= 20
    rows = index_rows()
    for problem, words, expected in SAMPLES:
        assert all(w in problem.lower() for w in words), f"{problem!r} lacks a cue word"
        hits = [open_ for have_want, open_ in rows if all(w in have_want for w in words)]
        assert len(hits) == 1, f"{problem!r}: {len(hits)} rows match {words}"
        if expected == NO_GUIDE:
            assert NO_GUIDE in hits[0], f"{problem!r}: row should say '{NO_GUIDE}'"
        else:
            assert expected in named_paths(hits[0]), f"{problem!r}: row does not name {expected}"


def test_index_names_real_files_and_no_guide_rows_name_none() -> None:
    for have_want, open_ in index_rows():
        for path in named_paths(open_):
            exists = (ROOT / path).is_file()
            if NO_GUIDE in open_:
                assert not exists, f"{path} exists: move its row out of '{NO_GUIDE}'"
            else:
                assert exists, f"{have_want!r} names a missing file: {path}"


def test_every_file_under_ds_mode_references_is_in_the_index() -> None:
    in_index = set().union(*(named_paths(open_) for _, open_ in index_rows()))
    on_disk = {p.relative_to(ROOT).as_posix() for p in (MODE / "references").rglob("*.md")}
    missing = sorted(on_disk - in_index)
    assert not missing, f"add to the ds-mode index: {missing}"


def test_ds_playbooks_live_only_under_ds_mode() -> None:
    general = ROOT / "skills" / "dot-mode" / "references" / "playbooks"
    for name in DS_PLAYBOOKS:
        assert (ROOT / PLAYBOOKS / f"{name}.md").is_file(), name
        assert not (general / f"{name}.md").exists(), f"{name} must not stay under dot-mode"


def test_every_guide_has_the_template_headings() -> None:
    template = (MODE / "references" / "guide-template.md").read_text()
    headings = re.findall(r"^## .+$", template, flags=re.M)
    assert "## Significance against the baseline" in headings
    for folder in GUIDE_FOLDERS:
        for guide in sorted((MODE / "references" / folder).glob("*.md")):
            text = guide.read_text()
            lacking = [h for h in headings if not re.search(f"^{re.escape(h)}$", text, re.M)]
            assert not lacking, f"{guide.relative_to(ROOT)} lacks {lacking}"


def test_paths_named_in_ds_playbooks_exist() -> None:
    """A playbook moved from dot-mode must not keep paths that only resolved there."""
    playbooks = MODE / "references" / "playbooks"
    for playbook in sorted(playbooks.glob("*.md")):
        for token in re.findall(r"`([^`\s]+\.md)`", playbook.read_text()):
            if token == "docs/ml_spec.md":  # the user's project file, not this repo's
                continue
            target = ROOT / token if "/" in token else playbooks / token
            assert target.is_file(), f"{playbook.name} names a missing file: {token}"
