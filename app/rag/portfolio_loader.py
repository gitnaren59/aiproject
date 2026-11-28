
import json
import logging
from pathlib import Path
from uuid import uuid5, NAMESPACE_URL

from qdrant_client.models import PointStruct

from app.ai.embedding_service import embedding_service
from app.rag.qdrant_service import qdrant_service

logger = logging.getLogger(__name__)

BASE_DIR = Path(__file__).resolve().parents[2]
PORTFOLIO_FILE = BASE_DIR / "knowledge_base" / "portfolio.json"

COLLECTION_NAME = "portfolio_knowledge"


class PortfolioLoader:

    def load_portfolio_file(self) -> list[dict]:
        """Read portfolio projects from JSON."""

        if not PORTFOLIO_FILE.exists():
            raise FileNotFoundError(
                f"Portfolio file not found: {PORTFOLIO_FILE}"
            )

        with open(PORTFOLIO_FILE, "r", encoding="utf-8") as file:
            data = json.load(file)

        projects = data.get("projects", [])

        if not isinstance(projects, list):
            raise ValueError("'projects' must be a list.")

        return projects

    def create_project_text(self, project: dict) -> str:
        """Combine project information for embedding generation."""

        fields = [
            f"Project: {project['name']}",
            f"Category: {project.get('category', '')}",
            f"Description: {project['description']}",
            f"Technologies: {', '.join(project.get('technologies', []))}",
            f"Skills: {', '.join(project.get('skills', []))}",
            f"Features: {', '.join(project.get('features', []))}"
        ]

        return "\n".join(fields)

    def ingest_projects(self) -> dict:
        """Generate embeddings and store portfolio projects in Qdrant."""

        projects = self.load_portfolio_file()

        if not projects:
            return {
                "status": "success",
                "total": 0,
                "message": "No portfolio projects found."
            }

        for project in projects:
            required_fields = ["id", "name", "description"]

            for field in required_fields:
                if not project.get(field):
                    raise ValueError(
                        f"Project is missing required field: {field}"
                    )

        project_texts = [
            self.create_project_text(project)
            for project in projects
        ]

        vectors = embedding_service.embed_texts(project_texts)

        points = []

        for project, vector in zip(projects, vectors):

            # Stable UUID prevents duplicate points on repeated ingestion.
            point_id = str(
                uuid5(NAMESPACE_URL, f"portfolio:{project['id']}")
            )

            points.append(
                PointStruct(
                    id=point_id,
                    vector=vector,
                    payload={
                        "project_id": project["id"],
                        "project_name": project["name"],
                        "category": project.get("category", ""),
                        "description": project["description"],
                        "technologies": project.get("technologies", []),
                        "skills": project.get("skills", []),
                        "features": project.get("features", []),
                        "source": "portfolio"
                    }
                )
            )

        qdrant_service.client.upsert(
            collection_name=COLLECTION_NAME,
            points=points
        )

        return {
            "status": "success",
            "total": len(points),
            "message": f"{len(points)} portfolio projects ingested successfully."
        }


portfolio_loader = PortfolioLoader()


if __name__ == "__main__":
    try:
        result = portfolio_loader.ingest_projects()
        print(result)

    except Exception as error:
        logger.exception("Portfolio ingestion failed")
        print("Error:", str(error))

    finally:
        qdrant_service.close()
