
"""Manual Gmail SMTP smoke test.

Run manually using:
python scripts/test_email_notification.py

Pytest collection will not send an email.
"""

from app.notifications.email_service import (
    email_notification_service
)


def main() -> None:
    result = email_notification_service.send_proposal_notification(
        project_title="AI Project Intelligence - Gmail Test",
        project_url="",
        budget="Not specified",
        proposal_text=(
            "This is a test notification from your AI Project Intelligence "
            "application. Gmail SMTP is working."
        ),
        proposal_id=0,
    )

    print(result)


if __name__ == "__main__":
    main()
