
from pathlib import Path
from uuid import uuid4

from qdrant_client import QdrantClient
from qdrant_client.models import Distance, PointStruct, VectorParams


class QdrantService:
    """Lazy local Qdrant connection."""

    def __init__(self):
        self.base_dir = Path(__file__).resolve().parents[2]
        self.storage_path = self.base_dir / "storage" / "qdrant"
        self.storage_path.mkdir(parents=True, exist_ok=True)

        self._client = None
        self._closed = False

    def _get_client(self) -> QdrantClient:
        if self._closed:
            raise RuntimeError(
                "QdrantService is closed. Create a new service instance."
            )

        if self._client is None:
            self._client = QdrantClient(
                path=str(self.storage_path)
            )

        return self._client

    def check_connection(self) -> bool:
        try:
            self._get_client().get_collections()
            return True
        except Exception as error:
            print("Qdrant connection failed:", error)
            return False

    def close(self):
        if self._client is not None and not self._closed:
            self._client.close()

        self._closed = True

    def create_collection(
        self,
        collection_name: str = "portfolio_knowledge"
    ):
        client = self._get_client()

        if client.collection_exists(collection_name):
            return {
                "status": "exists",
                "message": f"Collection '{collection_name}' already exists.",
            }

        client.create_collection(
            collection_name=collection_name,
            vectors_config=VectorParams(
                size=384,
                distance=Distance.COSINE
            ),
        )

        return {
            "status": "created",
            "message": f"Collection '{collection_name}' created successfully.",
        }

    def list_collections(self):
        collections = self._get_client().get_collections()

        return [
            collection.name
            for collection in collections.collections
        ]

    def add_project(
        self,
        project_name: str,
        description: str,
        vector: list[float],
        collection_name: str = "portfolio_knowledge",
    ):
        if len(vector) != 384:
            raise ValueError(
                "Project vector must have 384 dimensions."
            )

        point = PointStruct(
            id=str(uuid4()),
            vector=vector,
            payload={
                "project_name": project_name,
                "description": description,
                "category": "portfolio",
            },
        )

        self._get_client().upsert(
            collection_name=collection_name,
            points=[point],
        )

        return {
            "status": "success",
            "message": f"Project '{project_name}' stored successfully.",
        }

    def search_similar_projects(
        self,
        vector: list[float],
        limit: int = 5,
        collection_name: str = "portfolio_knowledge",
    ):
        results = self._get_client().query_points(
            collection_name=collection_name,
            query=vector,
            limit=limit,
            with_payload=True,
        )

        return [
            {
                "project_id": point.payload.get("project_id"),
                "project_name": point.payload.get("project_name"),
                "description": point.payload.get("description"),
                "category": point.payload.get("category"),
                "technologies": point.payload.get("technologies", []),
                "skills": point.payload.get("skills", []),
                "features": point.payload.get("features", []),
                "score": float(point.score),
            }
            for point in results.points
        ]


# Qdrant client is opened only when an operation is requested.
qdrant_service = QdrantService()
