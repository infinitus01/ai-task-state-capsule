"""Compare the real CLI to the checked-in schema, with date-time assertions enabled."""
import json
from pathlib import Path

import pytest
from jsonschema import Draft202012Validator, FormatChecker

from task_state_capsule import cli

ROOT = Path(__file__).resolve().parents[2]
MANIFEST = "STATE_MANIFEST.json"
FILES = [
    "TASK_STATUS_REPORT.md", "DECISION_LOG.md", "BRANCH_INFO.md",
    "RESUME_INSTRUCTIONS.md", "RECOVERY_CHECK.md", MANIFEST,
]
# Fixed inputs, independent of cli.REQUIRED_FILES, the clock and the random suffix.
BASE = {
    "schema_version": "0.2.0",
    "project_name": "R1",
    "capsule_type": "ai_task_state_capsule",
    "version_hash": "v20260705-1430-a1b2",
    "previous_version_hash": None,
    "branch": "main",
    "created_at": "2026-07-05T14:30:00Z",
    "created_by": "task-capsule-cli",
    "status": "draft",
    "files": FILES,
}


def contract_cases():
    """Yield case ID, JSON value, expected CLI error field and schema keyword."""
    yield "control", BASE, None, None
    for label, key, value, rule in [
        ("C01", "schema_version", None, "type"),
        ("C02", "created_by", None, "type"),
        ("C03", "status", [], "type"),
        ("C04", "created_at", "invalidZ", "format"),
        ("C05", "files", FILES + [FILES[0]], "uniqueItems"),
        ("status-null", "status", None, "type"),
        ("author-bool", "created_by", True, "type"),
        ("version-number", "schema_version", 2, "type"),
        ("kind", "capsule_type", "other", "const"),
        ("state-invalid", "version_hash", "bad", "pattern"),
        ("state-unicode", "version_hash", "v２０２６0705-1430-run", "pattern"),
        ("previous-unicode", "previous_version_hash", "v20260705-１２00-A", "oneOf"),
        ("previous-type", "previous_version_hash", 0, "oneOf"),
        ("previous-invalid", "previous_version_hash", "", "oneOf"),
        ("notes-type", "notes", None, "type"),
        ("sha-upper", "capsule_content_sha256", "F" * 64, "oneOf"),
        ("sha-short", "capsule_content_sha256", "0" * 63, "oneOf"),
        ("files-type", "files", "a", "type"),
        ("files-empty", "files", [], "minItems"),
        ("files-empty-name", "files", FILES + [""], "minLength"),
        ("files-duplicate-extra", "files", FILES + ["x", "x"], "uniqueItems"),
        ("files-object", "files", FILES + [{}], "type"),
        ("files-array", "files", FILES + [[]], "type"),
        ("files-null", "files", FILES + [None], "type"),
        ("files-number", "files", FILES + [1], "type"),
        ("time-null", "created_at", None, "type"),
        ("time-offset", "created_at", "2026-07-05T14:30:00+00:00", "pattern"),
        ("time-lower-z", "created_at", "2026-07-05T14:30:00z", "pattern"),
        # Keep the existing CLI's stricter nonblank and full-string checks.
        # Python's regex '$' may match immediately before a final newline.
        ("blank-project", "project_name", " ", None),
        ("blank-branch", "branch", "\t", None),
        ("lf-state", "version_hash", BASE["version_hash"] + "\n", None),
        ("lf-previous", "previous_version_hash", BASE["version_hash"] + "\n", None),
        ("lf-sha", "capsule_content_sha256", "a" * 64 + "\n", None),
        ("lf-time", "created_at", BASE["created_at"] + "\n", None),
    ]:
        yield label, BASE | {key: value}, key, rule

    for key in BASE:
        yield "missing-" + key, {k: v for k, v in BASE.items() if k != key}, key, "required"
    for key in ("schema_version", "created_by", "status", "branch", "project_name"):
        yield "empty-" + key, BASE | {key: ""}, key, "minLength"
    for name in FILES:
        listed = [n for n in FILES if n != name] + ["spare.md"]
        yield "unlisted-" + name, BASE | {"files": listed}, "files", "contains"
    for label, bad in [
        ("day", "2026-04-31T00:00:00Z"), ("leap", "2025-02-29T00:00:00Z"),
        ("hour", "2026-07-06T25:00:00Z"), ("minute", "2026-01-01T00:60:00Z"),
        ("second", "2026-01-01T00:00:60Z"), ("missing-seconds", "2026-07-05T14:30Z"),
        ("date-only", "2026-07-05Z"), ("space", "2026-07-05 14:30:00Z"),
        ("basic", "20260705T143000Z"), ("fraction", "2026-07-05T14:30:00.Z"),
        ("year-zero", "0000-01-01T00:00:00Z"), ("no-zone", "2026-07-05T14:30:00"),
    ]:
        yield "time-" + label, BASE | {"created_at": bad}, "created_at", "format"
    for label, extra in [
        ("legacy", {"schema_version": "0.1.2", "version_hash": "v20260706-2700-run2",
                    "previous_version_hash": "v20260706-2600-run2", "task_mode": "research"}),
        ("nullable", {"schema_version": "0.1.5", "capsule_content_sha256": None}),
        ("extension", {"custom": {"trials": [1, 2]}, "status": "paused"}),
        ("sha-syntax", {"capsule_content_sha256": "a" * 64}),
        ("notes-empty", {"notes": ""}),
        ("unicode", {"created_by": "測試者", "project_name": "任務膠囊"}),
        ("reordered", {"files": list(reversed(FILES))}),
        ("extra-name", {"files": FILES + ["optional.md"]}),
        ("leap-day", {"created_at": "2000-02-29T23:59:59Z"}),
        ("fraction", {"created_at": "2024-02-29T12:13:14.123456789Z"}),
        ("lower-t", {"created_at": "2024-02-29t00:00:00.1Z"}),
    ]:
        yield "ok-" + label, BASE | extra, None, None
    for label, value in [("array", []), ("null", None), ("string", "text")]:
        yield "root-" + label, value, MANIFEST, "type"


CASES = list(contract_cases())


@pytest.fixture(scope="module")
def validator():
    schema = json.loads((ROOT / "schemas/STATE_MANIFEST.schema.json").read_text(encoding="utf-8"))
    Draft202012Validator.check_schema(schema)
    # Explicit formats make a missing rfc3339-validator a setup error, never a silent pass.
    checker = FormatChecker(formats=["date-time"])
    assert not checker.conforms("invalidZ", "date-time")
    assert checker.conforms(BASE["created_at"], "date-time")
    return Draft202012Validator(schema, format_checker=checker)


@pytest.mark.parametrize("case,manifest,field,keyword", CASES, ids=[c[0] for c in CASES])
def test_contract(case, manifest, field, keyword, validator, tmp_path, capsys):
    violations = list(validator.iter_errors(manifest))
    if keyword is None:
        assert not violations, case
    else:
        assert keyword in {e.validator for e in violations}, case

    for name in FILES:
        (tmp_path / name).touch()
    path = tmp_path / MANIFEST
    raw = (json.dumps(manifest, ensure_ascii=False) + "\n").encode()
    path.write_bytes(raw)
    errors = cli.validate_manifest(manifest)
    result = cli.main(["verify", str(tmp_path)])
    out = capsys.readouterr()
    assert path.read_bytes() == raw
    assert not out.err
    if field is None:
        assert errors == []
        assert result == 0 and out.out.splitlines()[0] == "PASS"
    else:
        assert result == 1 and out.out.splitlines()[0] == "FAIL"
        assert any(field in error for error in errors)
        assert field in out.out


@pytest.mark.parametrize("raw", [b"{", b"\xff"], ids=["json", "utf8"])
def test_unreadable_manifest_fails_cleanly(tmp_path, raw, capsys):
    for name in FILES:
        (tmp_path / name).touch()
    (tmp_path / MANIFEST).write_bytes(raw)
    assert cli.main(["verify", str(tmp_path)]) == 1
    out = capsys.readouterr()
    assert out.out.startswith("FAIL\n") and "manifest parse failed" in out.out
    assert not out.err


def test_init_matches_schema_and_verifies(tmp_path, validator):
    target = tmp_path / "demo"
    assert cli.main(["init", str(target)]) == 0
    manifest = json.loads((target / MANIFEST).read_text(encoding="utf-8"))
    validator.validate(manifest)
    assert cli.main(["verify", str(target)]) == 0
