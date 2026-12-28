"""Deterministic pytest fixture for stdout compaction benchmarks (11 pass, 2 fail)."""


def _normalize_tag(raw: str) -> str:
    return raw.strip().lower().replace("_", "-")


def test_normalize_strips_whitespace():
    assert _normalize_tag("  JSON  ") == "json"


def test_normalize_replaces_underscore():
    assert _normalize_tag("non_interactive") == "non-interactive"


def test_normalize_preserves_hyphens():
    assert _normalize_tag("token-lean") == "token-lean"


def test_normalize_empty_string():
    assert _normalize_tag("") == ""


def test_normalize_mixed_case():
    assert _normalize_tag("Skill_MD") == "skill-md"


def test_sort_catalog_names_ascii():
    assert sorted(["ripgrep", "ast-grep", "fd"]) == ["ast-grep", "fd", "ripgrep"]


def test_dedupe_preserves_order():
    items = ["json", "dry-run", "json", "headless"]
    assert list(dict.fromkeys(items)) == ["json", "dry-run", "headless"]


def test_byte_ratio_rounding():
    raw, compact = 4414, 1521
    assert round((1 - compact / raw) * 100, 1) == 65.5


def test_exit_code_contract_pass():
    assert 0 == int(False)


def test_exit_code_contract_fail():
    assert 1 == int(True)


def test_projection_keeps_required_keys():
    row = {"file": "app.py", "line": 12, "column": 4, "code": "F401", "message": "unused"}
    assert set(row.keys()) == {"file", "line", "column", "code", "message"}


def test_max_bytes_flag_contract():
    expected = {"truncated": True, "limit_bytes": 4096}
    actual = {"truncated": False, "limit_bytes": 8192}
    assert actual == expected


def test_catalog_count_guard():
    actual_count = 95
    expected_count = 96
    assert actual_count == expected_count
