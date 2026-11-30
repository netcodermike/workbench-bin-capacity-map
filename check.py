"""Run the real command on the example and check failure behavior."""

import json
from pathlib import Path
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
assert report == {"placed": 13, "unplaced": {"Cable clip": 2}, "bins": {
    "Deep drawer": {"parts": {"Nylon spacer": 4}, "free": 0},
    "Screw tray": {"parts": {"M3 screw": 6}, "free": 0},
    "Clip rack": {"parts": {"Cable clip": 3}, "free": 0},
}}, report
from app import allocate
assert allocate({"parts": [], "bins": []}) == {"placed": 0, "unplaced": {}, "bins": {}}
reject({"parts": [{"name": "Screw", "count": 2}],
        "bins": [{"name": "A", "capacity": 4, "accepts": ["Unknown"]}]})
reject({"parts": [{"name": "Screw", "count": True}], "bins": []})
print("Sample and edge cases passed.")
