
import logging

from ollama import Client

from app.core.config import settings


logger = logging.getLogger(__name__)


class OllamaClient:

    """
    Local Ollama client.

    Responsibilities:
    1. Connect to local Ollama server.
    2. Check model availability.
    3. Generate AI responses.
    4. Handle connection errors.
    5. Reuse the same client instance.
    """

    def __init__(self):

        self.host = settings.OLLAMA_BASE_URL

        self.model_name = settings.OLLAMA_MODEL

        self.client = Client(
            host=self.host,
            timeout=180
        )

        logger.info(
            "Ollama client initialized: %s",
            self.host
        )

    def check_connection(self) -> bool:

        """
        Verify whether Ollama server is available.
        """

        try:

            self.client.list()

            logger.info("Ollama server connected successfully")

            return True

        except Exception as error:

            logger.error(
                "Ollama connection failed: %s",
                str(error)
            )

            return False

    def check_model_available(self) -> bool:

        """
        Check whether configured model exists locally.
        """

        try:

            response = self.client.list()

            available_models = [
                model.model
                for model in response.models
            ]

            model_available = any(
                model_name == self.model_name
                or model_name.split(":")[0]
                == self.model_name.split(":")[0]
                for model_name in available_models
            )

            if not model_available:

                logger.warning(
                    "Model not found: %s",
                    self.model_name
                )

                return False

            logger.info(
                "Model available: %s",
                self.model_name
            )

            return True

        except Exception as error:

            logger.error(
                "Model availability check failed: %s",
                str(error)
            )

            return False

    def generate_response(
        self,
        prompt: str,
        system_prompt: str = (
            "You are an expert AI software development assistant."
        ),
        temperature: float = 0.2,
        max_tokens: int = 1000
    ) -> str:

        """
        Generate text using local Llama model.

        Args:
            prompt: User input.
            system_prompt: AI instructions.
            temperature: Controls response randomness.
            max_tokens: Maximum generated tokens.

        Returns:
            Generated AI response.
        """

        if not prompt or not prompt.strip():

            raise ValueError(
                "Prompt cannot be empty."
            )

        if not 0 <= temperature <= 2:

            raise ValueError(
                "Temperature must be between 0 and 2."
            )

        if max_tokens < 1:

            raise ValueError(
                "max_tokens must be greater than zero."
            )

        try:

            logger.info(
                "Generating response using model: %s",
                self.model_name
            )

            response = self.client.chat(

                model=self.model_name,

                messages=[
                    {
                        "role": "system",
                        "content": system_prompt
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],

                options={
                    "temperature": temperature,
                    "num_predict": max_tokens
                },

                stream=False
            )

            result = response.message.content

            logger.info(
                "AI response generated successfully"
            )

            return result

        except Exception as error:

            logger.exception(
                "AI response generation failed"
            )

            raise RuntimeError(
                f"Ollama generation failed: {error}"
            ) from error


# Shared Ollama client instance
ollama_client = OllamaClient()
