
import os
import logging
from pathlib import Path
from threading import Lock
from typing import Optional

# Enforce offline mode before importing Hugging Face libraries.
os.environ["HF_HUB_OFFLINE"] = "1"
os.environ["TRANSFORMERS_OFFLINE"] = "1"

from sentence_transformers import SentenceTransformer

from app.core.config import settings


logger = logging.getLogger(__name__)


class ModelManager:
    """
    Central manager for locally installed AI embedding models.

    Responsibilities:
    1. Resolve local model path.
    2. Validate model availability.
    3. Load model only once.
    4. Reuse the loaded model.
    5. Expose model information.
    """

    def __init__(self):

        self._embedding_model: Optional[SentenceTransformer] = None

        self._lock = Lock()

        # Project root: C:\\aiproject
        self.base_dir = Path(__file__).resolve().parents[2]

        configured_path = Path(settings.EMBEDDING_MODEL)

        if configured_path.is_absolute():
            self.embedding_model_path = configured_path
        else:
            self.embedding_model_path = (
                self.base_dir / configured_path
            ).resolve()

        self.expected_dimension = 384

    def validate_embedding_model(self) -> bool:
        """
        Check whether the local embedding model exists.
        """

        if not self.embedding_model_path.exists():

            raise FileNotFoundError(
                f"Embedding model not found: "
                f"{self.embedding_model_path}"
            )

        if not self.embedding_model_path.is_dir():

            raise ValueError(
                "Embedding model path must be a directory."
            )

        config_file = (
            self.embedding_model_path / "modules.json"
        )

        if not config_file.exists():

            raise FileNotFoundError(
                "Model configuration file modules.json "
                "is missing."
            )

        return True

    def load_embedding_model(self) -> SentenceTransformer:
        """
        Load the embedding model locally.

        The model is loaded only once.
        """

        if self._embedding_model is not None:

            return self._embedding_model

        with self._lock:

            # Double-check after acquiring the lock.
            if self._embedding_model is not None:

                return self._embedding_model

            self.validate_embedding_model()

            logger.info(
                "Loading local embedding model: %s",
                self.embedding_model_path
            )

            self._embedding_model = SentenceTransformer(
                str(self.embedding_model_path),
                device="cpu",
                local_files_only=True
            )

            actual_dimension = (
                self._embedding_model
                .get_embedding_dimension()
            )

            if actual_dimension != self.expected_dimension:

                self._embedding_model = None

                raise ValueError(
                    f"Expected {self.expected_dimension} dimensions, "
                    f"but model returned {actual_dimension}."
                )

            logger.info(
                "Embedding model loaded successfully. Dimensions: %s",
                actual_dimension
            )

            return self._embedding_model

    def get_embedding_model(self) -> SentenceTransformer:
        """
        Return the loaded embedding model.
        """

        return self.load_embedding_model()

    def get_model_info(self) -> dict:
        """
        Return embedding model information.
        """

        model = self.load_embedding_model()

        return {
            "model_name": settings.EMBEDDING_MODEL,
            "model_path": str(self.embedding_model_path),
            "dimensions": model.get_embedding_dimension(),
            "device": "cpu",
            "offline_mode": True,
            "loaded": True
        }


# Create one shared ModelManager instance.
model_manager = ModelManager()
