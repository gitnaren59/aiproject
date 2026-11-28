
import json
import logging
from datetime import datetime, timedelta, timezone
from pathlib import Path

from app.connectors.freelancer_client import freelancer_client
from app.core.config import settings

logger = logging.getLogger(__name__)


class FreelancerService:

    def _fetch_mock_projects(self):
        fixture_path = (
            Path(__file__).resolve().parents[2]
            / "tests"
            / "fixtures"
            / "freelancer_projects.json"
        )

        if not fixture_path.exists():
            raise FileNotFoundError(
                f"Dummy JSON file not found: {fixture_path}"
            )

        with fixture_path.open("r", encoding="utf-8") as file:
            return json.load(file)

    def _filter_last_hour(self, projects):
        now = datetime.now(timezone.utc)
        cutoff = now - timedelta(hours=1)

        filtered = []

        for project in projects:
            timestamp = (
                project.get("time_submitted")
                or project.get("submitdate")
            )

            if not timestamp:
                continue

            posted_at = datetime.fromtimestamp(
                int(timestamp),
                tz=timezone.utc
            )

            if cutoff <= posted_at <= now:
                filtered.append(project)

        return filtered

    def fetch_projects(self, keyword=None, limit=None):

        if not settings.FREELANCER_ENABLED:
            raise ValueError("Freelancer integration is disabled.")

        if limit is None:
            limit = settings.FREELANCER_PROJECT_LIMIT

        mode = settings.FREELANCER_FETCH_MODE.upper()

        if mode == "MOCK":
            raw_data = self._fetch_mock_projects()

        elif mode == "LIVE":
            if not freelancer_client.check_configuration():
                raise ValueError(
                    "Freelancer OAuth token is not configured."
                )

            keywords = (
                [keyword.strip()]
                if keyword
                else [
                    item.strip()
                    for item in settings.FREELANCER_SEARCH_KEYWORDS.split(",")
                    if item.strip()
                ]
            )

            results = []

            for search_keyword in keywords:
                response = freelancer_client.search_projects(
                    keyword=search_keyword,
                    limit=limit
                )

                project_list = response.get("projects", [])
                recent_projects = self._filter_last_hour(project_list)

                results.append({
                    "keyword": search_keyword,
                    "result": {
                        **response,
                        "projects": recent_projects,
                        "total_count": len(recent_projects)
                    }
                })

            return {
                "mode": mode,
                "total_searches": len(results),
                "results": results
            }

        else:
            raise ValueError(
                "Invalid FREELANCER_FETCH_MODE. Use MOCK or LIVE."
            )

        # MOCK response uses the same nested structure as the fixture.
        results = raw_data.get("results", [])
        output = []

        for item in results:
            search_keyword = item.get("keyword", "")

            if keyword and keyword.strip().lower() != search_keyword.lower():
                continue

            response = item.get("result", {})
            project_list = response.get("projects", [])

            recent_projects = self._filter_last_hour(project_list)

            output.append({
                "keyword": search_keyword,
                "result": {
                    **response,
                    "projects": recent_projects,
                    "total_count": len(recent_projects)
                }
            })

        return {
            "mode": mode,
            "total_searches": len(output),
            "results": output
        }


freelancer_service = FreelancerService()
