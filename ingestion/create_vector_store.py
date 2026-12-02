
import pandas as pd

from database.employee_db import (
    load_employee_records
)

from retrieval.embedding_model import EmbeddingModel

from database.vector_db import VectorDatabase


EXCLUDED_COLUMNS = {
    "salary",
    "phone",
    "mobile",
    "email",
    "address",
    "date_of_birth",
    "dob",
    "aadhar",
    "aadhaar",
    "pan",
    "password"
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


def main():

    print("\nLoading employee records...")

    df = load_employee_records()

    print("Total employee records:", len(df))

    print("\nConverting records into text...")

    documents = convert_records_to_text(df)

    # Initialize embedding model
    embedding_model = EmbeddingModel()

    print("\nGenerating embeddings...")

    embeddings = embedding_model.generate_embeddings(
        documents
    )

    # Generate unique IDs
    ids = [
        f"employee_{index}"
        for index in range(len(documents))
    ]

    # Create metadata
    metadatas = []

    for index, (_, row) in enumerate(df.iterrows()):

        metadata = {
            "source": "employee_csv",
            "record_index": index
        }

        # Include employee ID if available
        for column in df.columns:

            if column.lower() in [
                "employee_id",
                "employeeid",
                "emp_id",
                "empid"
            ]:

                if pd.notna(row[column]):
                    metadata["employee_id"] = str(row[column])

                break

        metadatas.append(metadata)

    # Connect to ChromaDB
    vector_db = VectorDatabase()

    # Remove previous imported employee records
    vector_db.collection.delete(
        where={"source": "employee_csv"}
    )

    print("\nStoring embeddings in ChromaDB...")

    # Store records in batches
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


if __name__ == "__main__":
    main()
