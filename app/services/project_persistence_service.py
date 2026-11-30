
import logging

from sqlalchemy.orm import Session

from app.database import repository
from app.services.project_intelligence import project_intelligence
from app.services.proposal_generator import proposal_generator
from app.notifications.email_service import email_notification_service

logger = logging.getLogger(__name__)


class ProjectPersistenceService:

    def analyze_and_save(
        self,
        db: Session,
        project_data: dict
    ) -> dict:

        try:
            # STEP 1: Run AI analysis only once.
            result = project_intelligence.analyze(
                project_title=project_data["title"],
                project_description=project_data["description"],
                budget=project_data.get(
                    "budget", "Not specified"
                )
            )

            # STEP 2: Save project details.
            project = repository.create_or_update_project(
                db,
                project_data
            )

            # STEP 3: Save AI analysis.
            repository.save_project_analysis(
                db,
                project.id,
                result
            )

            # STEP 4: Commit project and analysis.
            db.commit()

            return {
                "project_id": project.id,
                "project": {
                    "title": project.title,
                    "platform": project.platform,
                    "status": project.status
                },
                "analysis": result["analysis"],
                "skill_matching": result["skill_matching"],
                "suitability": result["suitability"],
                "portfolio_projects": result["portfolio_projects"],
                "database_status": "saved"
            }

        except Exception:
            db.rollback()
            logger.exception("Project persistence failed")
            raise

    def generate_and_save_proposal(
        self,
        db: Session,
        project_id: int
    ) -> dict:

        try:
            # STEP 1: Load project and saved analysis.
            project = repository.get_project_by_id(
                db,
                project_id
            )

            if project is None:
                raise ValueError(
                    f"Project {project_id} not found."
                )

            if project.analysis is None:
                raise ValueError(
                    f"Saved analysis not found for project {project_id}."
                )

            # STEP 2: Reconstruct analysis from database.
            saved_analysis = {
                "analysis": project.analysis.analysis,
                "skill_matching": project.analysis.skill_matching,
                "suitability": project.analysis.suitability,
                "portfolio_projects": project.analysis.portfolio_projects
            }

            # STEP 3: Generate proposal using saved analysis.
            # No second project_intelligence.analyze() call.
            result = proposal_generator.generate_proposal(
                project_title=project.title,
                project_description=project.description,
                budget=project.budget,
                analysis_result=saved_analysis
            )

            # STEP 4: Save proposal draft.
            proposal = repository.save_proposal(
                db,
                project.id,
                result
            )

            # Keep values before commit.
            proposal_id = proposal.id
            proposal_text = proposal.proposal_text
            project_title = project.title
            project_url = project.project_url
            project_budget = project.budget

            # STEP 5: Commit proposal before email.
            db.commit()

        except Exception:
            db.rollback()
            logger.exception("Proposal persistence failed")
            raise

        # STEP 6: Send notification after database commit.
        try:
            email_result = (
                email_notification_service.send_proposal_notification(
                    project_title=project_title,
                    project_url=project_url,
                    budget=project_budget,
                    proposal_text=proposal_text,
                    proposal_id=proposal_id
                )
            )

        except Exception as exc:
            logger.exception(
                "Proposal saved, but email notification failed."
            )

            email_result = {
                "success": False,
                "status": "failed",
                "message": str(exc)
            }

        return {
            "project_id": project_id,
            "proposal_id": proposal_id,
            "proposal": proposal_text,
            "character_count": len(proposal_text),
            "status": "draft",
            "requires_user_approval": True,
            "database_status": "saved",
            "email_notification": email_result
        }


project_persistence_service = ProjectPersistenceService()
