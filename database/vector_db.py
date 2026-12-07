
import chromadb

from pathlib import Path


# ==========================================
# PROJECT PATHS
# ==========================================

BASE_DIR = Path(__file__).resolve().parents[1]

CHROMA_PATH = BASE_DIR / "database" / "chroma_db"


# ==========================================
# VECTOR DATABASE
# ==========================================

class VectorDatabase:

    def __init__(self):

        self.client = chromadb.PersistentClient(
            path=str(CHROMA_PATH)
        )

        # Existing employee collection.
        # Do not delete or recreate this collection.
        self.employee_collection = self.client.get_or_create_collection(
            name="employee_collection",
            metadata={"hnsw:space": "cosine"}
        )

        # Separate collection for company documents.
        self.company_collection = self.client.get_or_create_collection(
            name="company_collection",
            metadata={"hnsw:space": "cosine"}
        )

        # Backward compatibility:
        # Existing employee ingestion code uses vector_db.collection.
        self.collection = self.employee_collection

        print("ChromaDB connected successfully!")

    # ======================================
    # GET COLLECTION
    # ======================================

    def get_collection(self, collection_name="employee"):

        if collection_name == "employee":
            return self.employee_collection

        elif collection_name == "company":
            return self.company_collection

        else:
            raise ValueError(
                f"Unknown collection: {collection_name}"
            )

    # ======================================
    # CONVERT EMBEDDINGS
    # ======================================

    @staticmethod
    def convert_embeddings(embeddings):

        if hasattr(embeddings, "tolist"):
            return embeddings.tolist()

        return embeddings

    # ======================================
    # ADD / UPDATE DOCUMENTS
    # ======================================

    def add_documents(
        self,
        documents,
        embeddings,
        ids,
        metadatas,
        collection_name="employee"
    ):

        if not documents:
            print("No documents to store.")
            return

        if not (
            len(documents)
            == len(embeddings)
            == len(ids)
            == len(metadatas)
        ):
            raise ValueError(
                "Documents, embeddings, IDs and metadata "
                "must have equal lengths."
            )

        collection = self.get_collection(collection_name)

        embedding_data = self.convert_embeddings(embeddings)

        # Upsert inserts new documents and updates existing IDs.
        collection.upsert(
            documents=documents,
            embeddings=embedding_data,
            ids=ids,
            metadatas=metadatas
        )

        print(
            f"Stored or updated {len(documents)} "
            f"documents in {collection_name}_collection."
        )

    # ======================================
    # BUILD METADATA FILTER
    # ======================================

    @staticmethod
    def build_metadata_filter(
        employee_id=None,
        department=None,
        designation=None,
        reporting_manager_id=None,
        employment_status=None,
        source=None
    ):

        filters = []

        filter_values = {
            "employee_id": employee_id,
            "department": department,
            "designation": designation,
            "reporting_manager_id": reporting_manager_id,
            "employment_status": employment_status,
            "source": source
        }

        for key, value in filter_values.items():

            if value is not None:

                filters.append({
                    key: str(value)
                })

        if not filters:
            return None

        if len(filters) == 1:
            return filters[0]

        return {
            "$and": filters
        }

    # ======================================
    # SEARCH DOCUMENTS
    # ======================================

    def search(
        self,
        query_embedding,
        n_results=5,
        where=None,
        collection_name="employee"
    ):

        collection = self.get_collection(collection_name)

        total_documents = collection.count()

        if total_documents == 0:

            return {
                "ids": [[]],
                "documents": [[]],
                "metadatas": [[]],
                "distances": [[]]
            }

        embedding = self.convert_embeddings(
            [query_embedding]
        )

        search_parameters = {
            "query_embeddings": embedding,
            "n_results": min(n_results, total_documents),
            "include": [
                "documents",
                "metadatas",
                "distances"
            ]
        }

        if where is not None:
            search_parameters["where"] = where

        results = collection.query(**search_parameters)

        return results

    # ======================================
    # SEARCH BY METADATA
    # ======================================

    def search_by_metadata(
        self,
        query_embedding,
        n_results=5,
        employee_id=None,
        department=None,
        designation=None,
        reporting_manager_id=None,
        employment_status=None,
        collection_name="employee"
    ):

        where_filter = self.build_metadata_filter(
            employee_id=employee_id,
            department=department,
            designation=designation,
            reporting_manager_id=reporting_manager_id,
            employment_status=employment_status
        )

        return self.search(
            query_embedding=query_embedding,
            n_results=n_results,
            where=where_filter,
            collection_name=collection_name
        )

    # ======================================
    # GET TOTAL DOCUMENTS
    # ======================================

    def get_total_documents(self, collection_name="employee"):

        collection = self.get_collection(collection_name)

        return collection.count()

    # ======================================
    # GET ALL METADATA
    # ======================================

    def get_all_metadata(self, collection_name="employee"):

        collection = self.get_collection(collection_name)

        results = collection.get(
            include=["metadatas"]
        )

        return results.get("metadatas", [])

    # ======================================
    # GET DOCUMENT BY ID
    # ======================================

    def get_document_by_id(
        self,
        document_id,
        collection_name="employee"
    ):

        collection = self.get_collection(collection_name)

        return collection.get(
            ids=[document_id],
            include=["documents", "metadatas"]
        )


# ==========================================
# TEST
# ==========================================

if __name__ == "__main__":

    vector_db = VectorDatabase()

    print("\nVECTOR DATABASE STATUS")
    print("=" * 40)

    print(
        "Employee documents:",
        vector_db.get_total_documents("employee")
    )

    print(
        "Company documents:",
        vector_db.get_total_documents("company")
    )

    print("\nSample employee metadata:")

    employee_metadata = vector_db.get_all_metadata("employee")

    if employee_metadata:
        print(employee_metadata[0])

    print("\nVector database verification completed.")
