"""Optional notification facade.

Proposal notifications are currently sent by ProjectPersistenceService after
its database commit. This facade remains available for generic notifications.
"""

import logging

from app.notifications.email_service import email_notification_service
from app.notifications.whatsapp_service import whatsapp_service

logger = logging.getLogger(__name__)


class NotificationService:
    @staticmethod
    def build_message(project: dict, proposal: dict) -> tuple[str, str]:
        title = project.get("title", "Untitled project")
        budget = project.get("budget", "Not specified")
        url = project.get("project_url") or "Not available"
        subject = f"New AI Proposal Draft: {title}"
        body = f"""AI PROJECT INTELLIGENCE
=======================

Project: {title}
Platform: {project.get('platform', 'Freelancer')}
Budget: {budget}
Project URL: {url}

Proposal ID: {proposal.get('proposal_id')}
Proposal Status: {proposal.get('status', 'draft')}
Characters: {proposal.get('character_count', 0)}

PROPOSAL DRAFT
--------------

{proposal.get('proposal', '')}

Approval required before submitting any bid.
This is an internal notification.
"""
        return subject, body.strip()

    def notify(self, project: dict, proposal: dict) -> dict:
        subject, body = self.build_message(project, proposal)
        results = {}

        try:
            results["email"] = email_notification_service.send_proposal_notification(
                project_title=project.get("title", "Untitled project"),
                project_url=project.get("project_url"),
                budget=project.get("budget", "Not specified"),
                proposal_text=proposal.get("proposal", ""),
                proposal_id=proposal.get("proposal_id"),
            )
        except Exception as error:
            logger.exception("Email notification failed")
            results["email"] = {
                "success": False,
                "status": "failed",
                "error": str(error),
            }

        try:
            results["whatsapp"] = whatsapp_service.send_text(body)
        except Exception as error:
            logger.exception("WhatsApp notification failed")
            results["whatsapp"] = {
                "success": False,
                "status": "failed",
                "error": str(error),
            }

        return results


notification_service = NotificationService()
