
import logging
import requests

from app.core.config import settings

logger = logging.getLogger(__name__)


class WhatsAppService:

    def send_text(self, message: str) -> dict:

        if not settings.WHATSAPP_ENABLED:
            return {
                "success": False,
                "status": "disabled",
                "message": "WhatsApp notifications are disabled.",
            }

        required = [
            settings.WHATSAPP_ACCESS_TOKEN,
            settings.WHATSAPP_PHONE_NUMBER_ID,
            settings.WHATSAPP_RECIPIENT_NUMBER,
            settings.WHATSAPP_API_VERSION,
        ]

        if not all(required):
            raise ValueError("WhatsApp configuration is incomplete.")

        url = (
            f"https://graph.facebook.com/"
            f"{settings.WHATSAPP_API_VERSION}/"
            f"{settings.WHATSAPP_PHONE_NUMBER_ID}/messages"
        )

        headers = {
            "Authorization": (
                f"Bearer {settings.WHATSAPP_ACCESS_TOKEN}"
            ),
            "Content-Type": "application/json",
        }

        payload = {
            "messaging_product": "whatsapp",
            "recipient_type": "individual",
            "to": settings.WHATSAPP_RECIPIENT_NUMBER,
            "type": "text",
            "text": {
                "preview_url": False,
                "body": message,
            },
        }

        try:
            response = requests.post(
                url,
                headers=headers,
                json=payload,
                timeout=30,
            )

            response.raise_for_status()

            return {
                "success": True,
                "status": "sent",
                "response": response.json(),
            }

        except requests.RequestException:
            logger.exception("WhatsApp notification failed")
            raise


whatsapp_service = WhatsAppService()
