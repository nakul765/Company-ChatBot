
import chromadb
from pathlib import Path


# Persistent database location
BASE_DIR = Path(__file__).resolve().parents[1]

CHROMA_PATH = BASE_DIR / "database" / "chroma_db"


class VectorDatabase:

    def __init__(self):

        # Create persistent ChromaDB client
        self.client = chromadb.PersistentClient(
            path=str(CHROMA_PATH)
        )

        # Create or connect to employee collection
        self.collection = self.client.get_or_create_collection(
            name="employee_collection",
            metadata={"hnsw:space": "cosine"}
        )

        print("ChromaDB connected successfully!")

    def add_documents(self, documents, embeddings, ids, metadatas):

        self.collection.add(
            documents=documents,
            embeddings=embeddings.tolist(),
            ids=ids,
            metadatas=metadatas
        )

        print(f"Stored {len(documents)} documents successfully!")

    def search(self, query_embedding, n_results=5):

        results = self.collection.query(
            query_embeddings=[query_embedding.tolist()],
            n_results=min(n_results, self.collection.count()),
            include=["documents", "metadatas", "distances"]
        )

        return results

    def get_total_documents(self):

        return self.collection.count()


if __name__ == "__main__":

    vector_db = VectorDatabase()

    print(
        "Total stored documents:",
        vector_db.get_total_documents()
    )

