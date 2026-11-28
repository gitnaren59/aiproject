
import json
from pathlib import Path

from app.core.config import settings
from app.connectors.freelancer_client import freelancer_client


PROJECT_ROOT = Path(__file__).resolve().parents[2]


def extract_mock_projects(data: dict) -> list[dict]:
    """Extract projects from the saved Freelancer API response."""
    projects = []

    for item in data.get("results", []):
        result = item.get("result") or {}
        projects.extend(result.get("projects") or [])

    return projects


def fetch_mock_projects() -> list[dict]:
    file_path = PROJECT_ROOT / settings.FREELANCER_MOCK_JSON

    if not file_path.exists():
        raise FileNotFoundError(
            f"Freelancer mock JSON not found: {file_path}"
        )

    with file_path.open("r", encoding="utf-8") as file:
        data = json.load(file)

    return extract_mock_projects(data)


def fetch_live_projects() -> list[dict]:
    if not settings.FREELANCER_ENABLED:
        raise RuntimeError("Freelancer integration is disabled.")

    if not settings.FREELANCER_OAUTH_TOKEN:
        raise RuntimeError("Freelancer OAuth token is missing.")

    keywords = [
        keyword.strip()
        for keyword in settings.FREELANCER_SEARCH_KEYWORDS.split(",")
        if keyword.strip()
    ]

    projects_by_id = {}

    for keyword in keywords:
        response = freelancer_client.search_projects(
            keyword=keyword,
            limit=settings.FREELANCER_PROJECT_LIMIT,
        )

        for project in response.get("projects", []):
            project_id = project.get("id")

            if project_id is not None:
                projects_by_id[str(project_id)] = project

    return list(projects_by_id.values())


def fetch_projects() -> list[dict]:
    mode = settings.FREELANCER_FETCH_MODE.upper()

    if mode == "MOCK":
        return fetch_mock_projects()

    if mode == "LIVE":
        return fetch_live_projects()

    raise ValueError(
        "FREELANCER_FETCH_MODE must be MOCK or LIVE"
    )
