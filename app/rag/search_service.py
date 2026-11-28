
from app.ai.embedding_service import embedding_service
from app.rag.qdrant_service import qdrant_service

COLLECTION_NAME = "portfolio_knowledge"


class PortfolioSearchService:

    def search_portfolio(
        self,
        query: str,
        limit: int = 5,
        score_threshold: float = 0.0
    ) -> list[dict]:
        """
        Search portfolio projects using semantic similarity.
        """

        if not query or not query.strip():
            raise ValueError("Search query cannot be empty.")

        if limit < 1:
            raise ValueError("Limit must be greater than zero.")

        if not -1 <= score_threshold <= 1:
            raise ValueError("Score threshold must be between -1 and 1.")

        query_vector = embedding_service.embed_text(query)

        results = qdrant_service.search_similar_projects(
            vector=query_vector,
            limit=limit,
            collection_name=COLLECTION_NAME
        )

        return [
            result
            for result in results
            if result["score"] >= score_threshold
        ]


portfolio_search_service = PortfolioSearchService()
