
import logging
import smtplib
from email.message import EmailMessage

from app.core.config import settings

logger = logging.getLogger(__name__)


class EmailNotificationService:

    def send_proposal_notification(
        self,
        project_title: str,
        project_url: str,
        budget: str,
        proposal_text: str,
        proposal_id: int
    ) -> dict:

        if not settings.EMAIL_ENABLED:
            return {
                "success": False,
                "status": "disabled"
            }

        required_settings = [
            settings.SMTP_HOST,
            settings.SMTP_USERNAME,
            settings.SMTP_PASSWORD,
            settings.EMAIL_FROM,
            settings.NOTIFICATION_EMAIL
        ]

        if not all(required_settings):
            raise ValueError("Email configuration is incomplete.")

        message = EmailMessage()
        message["Subject"] = f"New AI Proposal Draft: {project_title}"
        message["From"] = settings.EMAIL_FROM
        message["To"] = settings.NOTIFICATION_EMAIL

        body = f"""
Hello,

Your AI-generated proposal draft is ready.

Project: {project_title}
Budget: {budget}
Proposal ID: {proposal_id}
Project URL: {project_url or "Not available"}

---------------- PROPOSAL DRAFT ----------------

{proposal_text}

------------------------------------------------

Please review this proposal before submitting it.

This is a draft only. No proposal has been submitted
to the client.

Regards,
AI Project Intelligence
"""

        message.set_content(body)

        try:
            with smtplib.SMTP(
                settings.SMTP_HOST,
                settings.SMTP_PORT,
                timeout=30
            ) as server:

                server.ehlo()
                server.starttls()
                server.ehlo()

                server.login(
                    settings.SMTP_USERNAME,
                    settings.SMTP_PASSWORD
                )

                server.send_message(message)

            logger.info(
                "Proposal notification sent for proposal %s",
                proposal_id
            )

            return {
                "success": True,
                "status": "sent",
                "recipient": settings.NOTIFICATION_EMAIL
            }

        except Exception:
            logger.exception("Proposal email notification failed")
            raise


email_notification_service = EmailNotificationService()
