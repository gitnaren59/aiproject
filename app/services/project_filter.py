
import time


class ProjectFilter:

    def __init__(self, max_age_minutes: int = 60):
        self.max_age_seconds = max_age_minutes * 60

    def is_recent(self, project: dict, now: int | None = None) -> bool:
        posted_at = project.get("posted_timestamp")

        if posted_at is None:
            return False

        current_time = now if now is not None else int(time.time())

        age = current_time - int(posted_at)

        return 0 <= age <= self.max_age_seconds

    def is_active(self, project: dict) -> bool:
        return (
            str(project.get("source_status", "")).lower() == "active"
            and str(
                project.get("frontend_project_status", "")
            ).lower() == "open"
        )

    def filter_projects(
        self,
        projects: list[dict],
        now: int | None = None
    ) -> dict:

        eligible = []
        rejected = {
            "inactive": 0,
            "older_than_one_hour": 0,
            "missing_timestamp": 0,
            "future_timestamp": 0,
        }

        current_time = now if now is not None else int(time.time())

        for project in projects:

            if not project.get("posted_timestamp"):
                rejected["missing_timestamp"] += 1
                continue

            if not self.is_active(project):
                rejected["inactive"] += 1
                continue

            age = current_time - int(project["posted_timestamp"])

            if age < 0:
                rejected["future_timestamp"] += 1
                continue

            if age > self.max_age_seconds:
                rejected["older_than_one_hour"] += 1
                continue

            eligible.append(project)

        return {
            "total_received": len(projects),
            "total_eligible": len(eligible),
            "rejected": rejected,
            "projects": eligible,
        }


project_filter = ProjectFilter(max_age_minutes=60)
