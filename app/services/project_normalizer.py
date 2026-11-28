
from datetime import datetime, timezone


class ProjectNormalizer:

    @staticmethod
    def normalize(project: dict) -> dict:
        """
        Convert a raw Freelancer API project into the format
        expected by the existing database repository.
        """

        external_id = project.get("id")

        if external_id is None:
            raise ValueError("Freelancer project ID is missing.")

        title = (project.get("title") or "").strip()

        if not title:
            raise ValueError(
                f"Project {external_id} has no title."
            )

        description = (
            project.get("description")
            or project.get("preview_description")
            or ""
        ).strip()

        if not description:
            description = "No project description provided."

        budget_data = project.get("budget") or {}
        currency_data = project.get("currency") or {}

        minimum = budget_data.get("minimum")
        maximum = budget_data.get("maximum")
        currency = currency_data.get("code") or ""

        if minimum is not None and maximum is not None:
            budget = f"{currency} {minimum} - {maximum}".strip()
        elif minimum is not None:
            budget = f"From {currency} {minimum}".strip()
        elif maximum is not None:
            budget = f"Up to {currency} {maximum}".strip()
        else:
            budget = "Not specified"

        seo_url = project.get("seo_url")
        project_url = (
            f"https://www.freelancer.com/projects/{seo_url}"
            if seo_url
            else None
        )

        posted_timestamp = (
            project.get("time_submitted")
            or project.get("submitdate")
        )

        posted_at = None

        if posted_timestamp is not None:
            posted_at = datetime.fromtimestamp(
                int(posted_timestamp),
                tz=timezone.utc
            )

        jobs = project.get("jobs") or []

        skills = [
            job.get("name")
            for job in jobs
            if isinstance(job, dict) and job.get("name")
        ]

        return {
            # Fields consumed by the existing repository
            "platform": "freelancer",
            "external_project_id": str(external_id),
            "title": title,
            "description": description,
            "budget": budget,
            "project_url": project_url,

            # Additional metadata for filtering and processing
            "posted_timestamp": (
                int(posted_timestamp)
                if posted_timestamp is not None
                else None
            ),
            "posted_at": posted_at,
            "source_status": project.get("status"),
            "frontend_project_status": project.get(
                "frontend_project_status"
            ),
            "skills": skills,
            "currency": currency,
            "raw_data": project,
        }


project_normalizer = ProjectNormalizer()
