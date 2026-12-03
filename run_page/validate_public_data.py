"""Check that the public Pages build has a usable activity export."""

import json
import sys
from pathlib import Path


def validate(path):
    rows = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(rows, list):
        raise TypeError("The public activity export must be an array.")
    if not rows:
        raise ValueError("The public activity export is empty.")
    ids = set()
    for index, row in enumerate(rows, start=1):
        if not isinstance(row, dict):
            raise TypeError(f"Activity {index} must be an object.")
        activity_id = row.get("run_id")
        if type(activity_id) is not int or activity_id in ids:
            raise ValueError(f"Activity {index} has an invalid or repeated ID.")
        if not row.get("type") or not row.get("start_date_local"):
            raise ValueError(f"Activity {index} lacks a sport or a local date.")
        ids.add(activity_id)
    return len(ids)


if __name__ == "__main__":
    try:
        count = validate(Path(sys.argv[1]))
    except (OSError, TypeError, ValueError) as error:
        raise SystemExit(str(error)) from None
    print(f"Validated {count} activities for Pages.")
