
from sentence_transformers import SentenceTransformer
from qdrant_client import QdrantClient
from qdrant_client.models import PointStruct

# Load local embedding model
model = SentenceTransformer(
    r"C:\aiproject\models\all-MiniLM-L6-v2",
    local_files_only=True
)

# Connect to local Qdrant
client = QdrantClient(path="storage/qdrant")

COLLECTION_NAME = "project_intelligence"

# Sample project data
project = {
    "id": 1,
    "title": "Python FastAPI Developer",
    "description": "Build REST APIs using Python, FastAPI and PostgreSQL",
    "budget": 500
}

# Generate embedding
text = project["title"] + " " + project["description"]

vector = model.encode(text).tolist()

# Store in Qdrant
client.upsert(
    collection_name=COLLECTION_NAME,
    points=[
        PointStruct(
            id=project["id"],
            vector=vector,
            payload=project
        )
    ]
)

print("Project stored successfully!")

# Search for similar projects
query = "Python API development"

query_vector = model.encode(query).tolist()

results = client.query_points(
    collection_name=COLLECTION_NAME,
    query=query_vector,
    limit=5
).points

print("\nSearch Results:")

for result in results:
    print(result.payload)
    print("Similarity:", result.score)
