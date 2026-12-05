
import pandas as pd

from database.employee_db import load_employee_records
from retrieval.embedding_model import EmbeddingModel
from database.vector_db import VectorDatabase


# Sensitive fields that should not be stored in the vector database.
# Email and salary are included for authorized Admin and HR queries.
EXCLUDED_COLUMNS = {
    "phone",
    "date_of_birth",
    "dob",
    "password",
    "aadhar",
    "aadhaar",
    "pan"
}


def convert_records_to_text(df):

    documents = []

    for _, row in df.iterrows():

        employee_details = []

        for column, value in row.items():

            if column.lower() in EXCLUDED_COLUMNS:
                continue

            if pd.notna(value):

                employee_details.append(
                    f"{column.replace('_', ' ').title()}: {value}"
                )

        documents.append("\n".join(employee_details))

    return documents


def create_metadata(row, index):

    metadata = {
        "source": "employee_csv",
        "record_index": index
    }

    if pd.notna(row.get("role")):

        metadata["role"] = str(row["role"]).strip()

    if pd.notna(row.get("index")):

        metadata["employee_index"] = int(row["index"])

    return metadata


def main():

    print("\nLoading employee records...")

    df = load_employee_records()

    print("Total employee records:", len(df))

    print("\nActual columns:")
    print(df.columns.tolist())

    print("\nConverting employee records into text...")

    documents = convert_records_to_text(df)

    print("Total documents:", len(documents))

    # Generate embeddings
    embedding_model = EmbeddingModel()

    print("\nGenerating embeddings...")

    embeddings = embedding_model.generate_embeddings(
        documents
    )

    # Generate document IDs
    ids = [
        f"employee_{index}"
        for index in range(len(documents))
    ]

    # Generate metadata
    print("\nCreating employee metadata...")

    metadatas = [
        create_metadata(row, index)
        for index, (_, row) in enumerate(df.iterrows())
    ]

    # Connect to ChromaDB
    vector_db = VectorDatabase()

    print("\nRemoving old employee records...")

    vector_db.collection.delete(
        where={"source": "employee_csv"}
    )

    print("\nStoring records in ChromaDB...")

    batch_size = 100

    for start in range(0, len(documents), batch_size):

        end = start + batch_size

        vector_db.add_documents(
            documents[start:end],
            embeddings[start:end],
            ids[start:end],
            metadatas[start:end]
        )

    print("\nVector database created successfully!")

    print(
        "Total stored documents:",
        vector_db.get_total_documents()
    )

    print("\nSample employee document:")

    if documents:
        print(documents[0])

    print("\nSample metadata:")

    for metadata in metadatas[:5]:
        print(metadata)


if __name__ == "__main__":

    main()
