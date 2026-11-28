
import json
import time
import shutil
from pathlib import Path
from datetime import datetime, timezone

PROJECT_ROOT = Path(__file__).resolve().parents[1]

FIXTURE_PATH = (
    PROJECT_ROOT
    / "tests"
    / "fixtures"
    / "freelancer_projects.json"
)

BACKUP_PATH = FIXTURE_PATH.with_suffix(".json.bak")


def main():
    if not FIXTURE_PATH.exists():
        raise FileNotFoundError(
            f"Mock fixture not found: {FIXTURE_PATH}"
        )

    # Keep original fixture backup.
    shutil.copy2(FIXTURE_PATH, BACKUP_PATH)

    with FIXTURE_PATH.open("r", encoding="utf-8") as file:
        data = json.load(file)

    now = int(time.time())
    updated = 0

    for search in data.get("results", []):
        projects = search.get("result", {}).get("projects", [])

        for index, project in enumerate(projects):
            # Spread dummy submission times over the last 30 minutes.
            timestamp = now - (index * 180)

            project["time_submitted"] = timestamp
            project["submitdate"] = timestamp

            updated += 1

    with FIXTURE_PATH.open("w", encoding="utf-8") as file:
        json.dump(data, file, indent=4, ensure_ascii=False)

    print("Mock timestamps refreshed successfully.")
    print(f"Projects updated: {updated}")
    print(f"Current UTC time: {datetime.now(timezone.utc)}")
    print(f"Backup saved at: {BACKUP_PATH}")


if __name__ == "__main__":
    main()
