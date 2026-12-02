
import sqlite3
import pandas as pd

from pathlib import Path
from retrieval.embedding_model import EmbeddingModel


BASE_DIR = Path(__file__).resolve().parents[1]

DB_PATH = BASE_DIR / "database" / "hr_database.db"


# Avoid embedding confidential employee fields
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


def load_employee_records():

    conn = sqlite3.connect(DB_PATH)

    try:

        df = pd.read_sql_query(
            "SELECT * FROM employees",
            conn
        )

    finally:
        conn.close()

    return df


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

        employee_text = "\n".join(employee_details)

        documents.append(employee_text)

    return documents


def main():

    print("Loading employee records...")

    df = load_employee_records()

    print("Total records:", len(df))

    print("\nConverting employee records into text...")

    documents = convert_records_to_text(df)

    print("Documents created:", len(documents))

    print("\nLoading embedding model...")

    embedding_model = EmbeddingModel()

    print("\nGenerating employee embeddings...")

    embeddings = embedding_model.generate_embeddings(
        documents
    )

    print("\nEmbedding generation completed!")

    print("Total embeddings:", len(embeddings))

    print("Embedding dimensions:", embeddings.shape)

    print("\nSample employee document:")
    print(documents[0])

    print("\nSample embedding:")
    print(embeddings[0][:10])


if __name__ == "__main__":
    main()
