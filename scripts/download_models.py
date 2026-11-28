
from pathlib import Path

from sentence_transformers import SentenceTransformer


# Project root directory
BASE_DIR = Path(__file__).resolve().parents[1]

# Local model directory
MODEL_DIR = BASE_DIR / "models" / "all-MiniLM-L6-v2"

# Hugging Face model name
MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"


def download_embedding_model():

    print("=" * 60)
    print("AI PROJECT INTELLIGENCE - MODEL DOWNLOADER")
    print("=" * 60)

    if MODEL_DIR.exists() and any(MODEL_DIR.iterdir()):

        print("Model directory already exists:")
        print(MODEL_DIR)

        print("Skipping download.")
        return

    print("Downloading embedding model...")
    print("Model:", MODEL_NAME)

    try:

        model = SentenceTransformer(
            MODEL_NAME,
            device="cpu"
        )

        MODEL_DIR.mkdir(
            parents=True,
            exist_ok=True
        )

        model.save(str(MODEL_DIR))

        print("\nModel downloaded successfully!")
        print("Local path:", MODEL_DIR)

        print("Embedding dimensions:", model.get_embedding_dimension())

    except Exception as error:

        print("\nModel download failed!")
        print("Error:", str(error))

        raise


if __name__ == "__main__":

    download_embedding_model()
