import chromadb
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parents[1]

CHROMA_PATH = BASE_DIR / "database" / "chroma_db"


class VectorDatabase:

    def __init__(self):

        self.client = chromadb.PersistentClient(
            path=str(CHROMA_PATH)
        )

        self.collection = self.client.get_or_create_collection(
            name="employee_collection",
            metadata={"hnsw:space": "cosine"}
        )

        print("ChromaDB connected successfully!")

    def add_documents(self, documents, embeddings, ids, metadatas):

        if not documents:
            return

        self.collection.add(
            documents=documents,
            embeddings=embeddings.tolist(),
            ids=ids,
            metadatas=metadatas
        )

        print(f"Stored {len(documents)} documents successfully!")

    def build_metadata_filter(
        self,
        employee_id=None,
        department=None,
        role=None,
        designation=None,
        location=None
    ):

        filters = []

        filter_fields = {
            "employee_id": employee_id,
            "department": department,
            "role": role,
            "designation": designation,
            "location": location
        }

        for key, value in filter_fields.items():

            if value is not None:

                cleaned_value = str(value).strip()

                if cleaned_value:

                    filters.append({key: cleaned_value})

        if not filters:

            return None

        if len(filters) == 1:

            return filters[0]

        return {"$and": filters}

    def search(
        self,
        query_embedding,
        n_results=5,
        where=None
    ):

        total_documents = self.collection.count()

        if total_documents == 0:
            return {
                "documents": [[]],
                "metadatas": [[]],
                "distances": [[]]
            }

        search_arguments = {

            "query_embeddings": [
                query_embedding.tolist()
            ],

            "n_results": min(
                n_results,
                total_documents
            ),

            "include": [
                "documents",
                "metadatas",
                "distances"
            ]

        }

        if where is not None:

            search_arguments["where"] = where

        results = self.collection.query(
            **search_arguments
        )

        return results

    def search_by_metadata(
        self,
        query_embedding,
        n_results=5,
        employee_id=None,
        department=None,
        role=None,
        designation=None,
        location=None
    ):

        where_filter = self.build_metadata_filter(
            employee_id=employee_id,
            department=department,
            role=role,
            designation=designation,
            location=location
        )

        return self.search(
            query_embedding=query_embedding,
            n_results=n_results,
            where=where_filter
        )

    def get_total_documents(self):

        return self.collection.count()

    def get_all_metadata(self):

        return self.collection.get(
            include=["metadatas"]
        )


if __name__ == "__main__":

    vector_db = VectorDatabase()

    print(
        "\nTotal stored documents:",
        vector_db.get_total_documents()
    )

    print("\nSample metadata:")

    metadata = vector_db.get_all_metadata()

    for item in metadata["metadatas"][:5]:

        print(item)