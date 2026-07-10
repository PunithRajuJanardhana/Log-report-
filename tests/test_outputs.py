import json
import re
from collections import Counter
from pathlib import Path

REPORT_PATH = Path("/app/report.json")
LOG_PATH = Path("/app/access.log")

REQUIRED_FIELDS = ("total_requests", "unique_ips", "top_path")


def _expected():
    paths, ips, total = Counter(), set(), 0
    with open(LOG_PATH) as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            total += 1
            ips.add(line.split()[0])
            m = re.search(r'"(?:GET|POST|PUT|DELETE|HEAD|PATCH) (\S+) ', line)
            if m:
                paths[m.group(1)] += 1
    top_count = max(paths.values())
    top_candidates = {p for p, c in paths.items() if c == top_count}
    return {
        "total_requests": total,
        "unique_ips": len(ips),
        "top_candidates": top_candidates,
    }


def test_criterion_1_report_exists_and_is_valid_json():
    """Verifies instruction.md success criterion 1, report.json exists and is valid JSON."""
    assert REPORT_PATH.exists(), "no report.json found at /app/report.json"
    text = REPORT_PATH.read_text()
    try:
        data = json.loads(text)
    except json.JSONDecodeError as e:
        raise AssertionError(f"report.json is not valid JSON, {e}")
    assert isinstance(data, dict), "report.json must contain a JSON object"


def test_criterion_2_required_fields_present():
    """Verifies instruction.md success criterion 2, all three required fields are present with no missing keys."""
    data = json.loads(REPORT_PATH.read_text())
    missing = [k for k in REQUIRED_FIELDS if k not in data]
    assert not missing, f"report.json is missing required field(s), {missing}"


def test_criterion_3_values_match_access_log():
    """Verifies instruction.md success criterion 3, total_requests, unique_ips, and top_path match values recomputed from access.log."""
    data = json.loads(REPORT_PATH.read_text())
    expected = _expected()

    assert data["total_requests"] == expected["total_requests"], (
        f"total_requests, expected {expected['total_requests']}, got {data.get('total_requests')!r}"
    )
    assert data["unique_ips"] == expected["unique_ips"], (
        f"unique_ips, expected {expected['unique_ips']}, got {data.get('unique_ips')!r}"
    )
    assert data["top_path"] in expected["top_candidates"], (
        f"top_path, expected one of {sorted(expected['top_candidates'])}, got {data.get('top_path')!r}"
    )