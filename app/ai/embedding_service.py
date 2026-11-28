
import logging
from typing import Sequence

import numpy as np

from app.ai.model_manager import model_manager

logger = logging.getLogger(__name__)


class EmbeddingService:
    """
    Converts text into numerical vectors and calculates
    semantic similarity using the local embedding model.
    """

    def __init__(self):
        self.model_manager = model_manager
        self.expected_dimension = 384

    def embed_text(self, text: str) -> list[float]:
        """
        Convert a single text into a 384-dimensional vector.
        """

        if not isinstance(text, str) or not text.strip():
            raise ValueError("Text cannot be empty.")

        model = self.model_manager.get_embedding_model()

        embeddings = model.encode(
            [text],
            convert_to_numpy=True,
            normalize_embeddings=True,
            show_progress_bar=False
        )

        vector = embeddings[0].astype(float).tolist()

        if len(vector) != self.expected_dimension:
            raise ValueError(
                f"Expected {self.expected_dimension} dimensions, "
                f"but received {len(vector)}."
            )

        return vector

    def embed_texts(self, texts: Sequence[str]) -> list[list[float]]:
        """
        Convert multiple texts into numerical vectors.
        """

        if not texts:
            return []

        if any(
            not isinstance(text, str) or not text.strip()
            for text in texts
        ):
            raise ValueError("All texts must be non-empty strings.")

        model = self.model_manager.get_embedding_model()

        embeddings = model.encode(
            list(texts),
            convert_to_numpy=True,
            normalize_embeddings=True,
            show_progress_bar=False
        )

        if embeddings.shape[1] != self.expected_dimension:
            raise ValueError(
                f"Expected {self.expected_dimension} dimensions, "
                f"but received {embeddings.shape[1]}."
            )

        return embeddings.astype(float).tolist()

    def cosine_similarity(
        self,
        vector_a: Sequence[float],
        vector_b: Sequence[float]
    ) -> float:
        """
        Calculate cosine similarity between two vectors.
        """

        a = np.asarray(vector_a, dtype=np.float32)
        b = np.asarray(vector_b, dtype=np.float32)

        if a.ndim != 1 or b.ndim != 1:
            raise ValueError("Both vectors must be one-dimensional.")

        if a.shape != b.shape:
            raise ValueError("Both vectors must have the same dimensions.")

        norm_a = np.linalg.norm(a)
        norm_b = np.linalg.norm(b)

        if norm_a == 0 or norm_b == 0:
            raise ValueError("Cannot compare zero-length vectors.")

        similarity = np.dot(a, b) / (norm_a * norm_b)

        return float(np.clip(similarity, -1.0, 1.0))

    def compare_texts(self, text_a: str, text_b: str) -> float:
        """
        Generate embeddings for two texts and compare them.
        """

        vectors = self.embed_texts([text_a, text_b])

        return self.cosine_similarity(
            vectors[0],
            vectors[1]
        )


# Shared service instance
embedding_service = EmbeddingService()
