
from qdrant_client import QdrantClient
from qdrant_client.models import (
    Distance,
    VectorParams
)

# Local persistent Qdrant database
QDRANT_PATH = "storage/qdrant"

COLLECTION_NAME = "project_intelligence"

# Initialize Qdrant
client = QdrantClient(path=QDRANT_PATH)


def create_collection():

    collections = client.get_collections().collections

    existing = [
        collection.name for collection in collections
    ]

    if COLLECTION_NAME not in existing:

        client.create_collection(
            collection_name=COLLECTION_NAME,
            vectors_config=VectorParams(
                size=384,
                distance=Distance.COSINE
            )
        )

        print("Qdrant collection created!")

    else:
        print("Qdrant collection already exists!")


if __name__ == "__main__":
    create_collection()
    print("Qdrant local database is ready!")
