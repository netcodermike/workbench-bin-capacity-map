"""Run the real command on the example and check failure behavior."""

import json
from pathlib import Path
from tempfile import TemporaryDirectory
import subprocess
import sys


def invoke(*arguments):
    result = subprocess.run([sys.executable, "app.py", *arguments], capture_output=True, text=True)
    assert result.returncode == 0, result.stderr
    return json.loads(result.stdout)


def reject(data):
    from tempfile import TemporaryDirectory

    with TemporaryDirectory() as temporary:
        path = Path(temporary) / "invalid.json"
        path.write_text(json.dumps(data), encoding="utf-8")
        result = subprocess.run([sys.executable, "app.py", str(path)], capture_output=True, text=True)
        assert result.returncode == 2 and result.stderr, result


report = invoke("sample.json")
assert report == {"free_slots": 0, "placed": 13, "unplaced": {"Cable clip": 2}, "bins": {
    "Deep drawer": {"parts": {"Nylon spacer": 4}, "free": 0},
    "Screw tray": {"parts": {"M3 screw": 6}, "free": 0},
    "Clip rack": {"parts": {"Cable clip": 3}, "free": 0},
}}, report
from app import allocate
assert allocate({"parts": [], "bins": []}) == {"free_slots": 0, "placed": 0, "unplaced": {}, "bins": {}}
reject({"parts": [{"name": "Screw", "count": 2}],
        "bins": [{"name": "A", "capacity": 4, "accepts": ["Unknown"]}]})
reject({"parts": [{"name": "Screw", "count": True}], "bins": []})
print("Sample and edge cases passed.")

root = Path(__file__).resolve().parent
with TemporaryDirectory() as directory:
    path = Path(directory) / "case.json"
    data = json.loads((root / "sample.json").read_text(encoding="utf-8"))
    data.update({'parts': [{'name': 'A', 'count': 2}], 'bins': [{'name': 'X', 'capacity': 4, 'accepts': ['A']}]})
    path.write_text(json.dumps(data), encoding="utf-8-sig")
    args = [sys.executable, "app.py"] + [str(path)]
    actual = json.loads(subprocess.check_output(args, cwd=root, timeout=30))
    assert actual["free_slots"] == 2, actual

    data.update({'bins': {}})
    path.write_text(json.dumps(data), encoding="utf-8")
    bad = subprocess.run(args, cwd=root, capture_output=True, timeout=30)
    assert bad.returncode == 2 and bad.stderr and not bad.stdout, bad
print("free_slots and input validation passed.")
