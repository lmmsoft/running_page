"""Convert local Garmin activity summaries into a private Dashboard preview."""

import argparse
import json
import math
from collections import Counter
from datetime import datetime, timedelta
from pathlib import Path
from tempfile import NamedTemporaryFile

SPORTS = {
    "running": "Run",
    "trail_running": "Run",
    "treadmill_running": "Run",
    "track_running": "Run",
    "cycling": "Ride",
    "road_biking": "Ride",
    "mountain_biking": "Ride",
    "indoor_cycling": "Ride",
    "rowing": "Rowing",
    "rowing_v2": "Rowing",
    "indoor_rowing": "Rowing",
    "lap_swimming": "Swim",
    "open_water_swimming": "Swim",
    "walking": "Walk",
    "hiking": "Hike",
    "strength_training": "WeightTraining",
}


def nonnegative(value):
    number = float(value or 0)
    if not math.isfinite(number) or number < 0:
        raise ValueError("invalid duration or distance")
    return number


def timestamp(value):
    return datetime.fromisoformat(value).strftime("%Y-%m-%d %H:%M:%S")


def activity(record):
    summary = record.get("summaryDTO") or record
    sport = (record.get("activityTypeDTO") or record["activityType"])["typeKey"]
    duration = nonnegative(summary.get("movingDuration") or summary["duration"])
    distance = nonnegative(summary.get("distance"))
    return {
        "run_id": -int(record["activityId"]),
        "name": SPORTS.get(sport, sport.replace("_", " ").title()),
        "type": SPORTS.get(sport, sport.replace("_", " ").title()),
        "subtype": sport,
        "start_date": timestamp(summary["startTimeGMT"]),
        "start_date_local": timestamp(summary["startTimeLocal"]),
        "moving_time": str(timedelta(seconds=round(duration))),
        "distance": distance,
        "average_speed": distance / duration if duration else 0,
        "source": "Garmin",
        "location_country": None,
        "summary_polyline": None,
        "elevation_gain": None,
        "average_heartrate": None,
        "streak": 0,
    }


def collect(folder):
    rows = {}
    ignored = 0
    for path in sorted(folder.glob("*.json")):
        record = json.loads(path.read_text())
        if not isinstance(record, dict) or "activityId" not in record:
            ignored += 1
            continue
        item = activity(record)
        key = item["run_id"]
        if key not in rows or record.get("summaryDTO"):
            rows[key] = item
    return (
        sorted(rows.values(), key=lambda row: (row["start_date"], row["run_id"])),
        ignored,
    )


def write_preview(destination, rows):
    with NamedTemporaryFile(
        mode="w", encoding="utf-8", dir=destination.parent, delete=False
    ) as handle:
        temporary = Path(handle.name)
        try:
            json.dump(rows, handle, ensure_ascii=False, indent=2, allow_nan=False)
            handle.write("\n")
            handle.close()
            temporary.replace(destination)
        finally:
            temporary.unlink(missing_ok=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    if not args.folder.is_dir():
        parser.error("folder does not exist")
    rows, ignored = collect(args.folder)
    if not rows:
        parser.error("no Garmin activity summaries found")
    if args.output:
        write_preview(args.output, rows)
    print(
        json.dumps(
            {
                "activities": len(rows),
                "by_sport": dict(Counter(row["type"] for row in rows)),
                "latest": rows[-1]["start_date_local"][:10],
                "non_activity_files": ignored,
            },
            ensure_ascii=False,
        )
    )


if __name__ == "__main__":
    main()
