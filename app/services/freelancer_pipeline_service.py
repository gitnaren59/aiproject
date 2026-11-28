"""End-to-end Freelancer project processing pipeline.

Fetches MOCK/LIVE projects using the existing data-source service, filters
active projects posted in the last hour, analyzes and persists them, and
creates proposal drafts for Strong/Potential Matches. It never submits bids.
"""

import logging
from sqlalchemy.orm import Session

from app.core.config import settings
from app.database import repository
from app.services.freelancer_data_source import fetch_projects
from app.services.project_filter import project_filter
from app.services.project_normalizer import project_normalizer
from app.services.project_persistence_service import (
    project_persistence_service,
)

logger = logging.getLogger(__name__)

ELIGIBLE_RECOMMENDATIONS = {"Strong Match", "Potential Match"}


class FreelancerPipelineService:
    def run(self, db: Session) -> dict:
        # 1. Fetch raw projects from configured MOCK or LIVE source.
        raw_projects = fetch_projects()

        # 2. Normalize raw Freelancer payloads into the app's common format.
        normalized_projects = []
        normalization_errors = []
        for raw_project in raw_projects:
            try:
                normalized_projects.append(
                    project_normalizer.normalize(raw_project)
                )
            except Exception as exc:
                logger.exception("Could not normalize Freelancer project")
                normalization_errors.append({
                    "external_project_id": raw_project.get("id"),
                    "error": str(exc),
                })

        # 3. Keep only active/open projects posted within the last 60 minutes.
        filter_result = project_filter.filter_projects(normalized_projects)

        processed = []
        errors = list(normalization_errors)

        # 4. Analyze and save each eligible project. The persistence service
        # commits each project independently, so one failure won't lose others.
        for project_data in filter_result["projects"]:
            external_id = project_data["external_project_id"]
            try:
                saved = project_persistence_service.analyze_and_save(
                    db, project_data
                )
                recommendation = (
                    saved.get("suitability", {}).get("recommendation", "")
                )

                item = {
                    "project_id": saved["project_id"],
                    "external_project_id": external_id,
                    "title": project_data["title"],
                    "recommendation": recommendation,
                    "proposal": None,
                }

                # 5. Create a draft only for the two eligible match classes.
                # Avoid creating another draft every time the pipeline runs.
                if recommendation in ELIGIBLE_RECOMMENDATIONS:
                    existing = repository.get_project_by_id(
                        db, saved["project_id"]
                    )
                    has_pending_draft = bool(
                        existing
                        and any(
                            proposal.status == "draft"
                            and proposal.requires_user_approval
                            for proposal in existing.proposals
                        )
                    )
                    if has_pending_draft:
                        item["proposal"] = "existing_draft"
                    else:
                        item["proposal"] = (
                            project_persistence_service.generate_and_save_proposal(
                                db, saved["project_id"]
                            )
                        )

                processed.append(item)

            except Exception as exc:
                logger.exception(
                    "Freelancer pipeline failed for project %s", external_id
                )
                errors.append({
                    "external_project_id": external_id,
                    "title": project_data.get("title"),
                    "error": str(exc),
                })
                db.rollback()

        return {
            "status": "completed_with_errors" if errors else "completed",
            "mode": settings.FREELANCER_FETCH_MODE.upper(),
            "summary": {
                "total_fetched": len(raw_projects),
                "total_normalized": len(normalized_projects),
                "total_eligible_last_hour": filter_result["total_eligible"],
                "total_processed": len(processed),
                "total_errors": len(errors),
                "rejected": filter_result["rejected"],
            },
            "processed_projects": processed,
            "errors": errors,
            "bid_submission": "Not performed. User approval is required.",
        }


freelancer_pipeline_service = FreelancerPipelineService()
