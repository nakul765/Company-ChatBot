
import hashlib
import sys
import pandas as pd

from pathlib import Path

from database.employee_db import load_employee_records
from retrieval.embedding_model import EmbeddingModel
from database.vector_db import VectorDatabase

from docx import Document as load_docx
from docx.text.paragraph import Paragraph
from docx.table import Table


# ==========================================
# PROJECT CONFIGURATION
# ==========================================

BASE_DIR = Path(__file__).resolve().parents[1]

BATCH_SIZE = 100

# Employee configuration
COLLECTION_SOURCE = "employee_csv"

# Company document configuration
COMPANY_SOURCE = "company_docx"

COMPANY_DOCUMENT_PATH = (
    BASE_DIR
    / "data"
    / "company_documents"
    / "CompanyInfo.docx"
)

CHUNK_SIZE = 1200
CHUNK_OVERLAP = 200


# ==========================================
# EMPLOYEE CONFIGURATION
# ==========================================

SAFE_EMPLOYEE_FIELDS = [
    "employee_id",
    "first_name",
    "last_name",
    "department",
    "designation",
    "employment_type",
    "employment_status",
    "joining_date",
    "work_location",
    "work_mode",
    "skills",
    "experience_years",
    "education",
    "certifications",
    "city",
    "state",
    "country"
]

REQUIRED_FIELDS = [
    "employee_id",
    "first_name",
    "last_name",
    "department",
    "designation"
]


# ==========================================
# EMPLOYEE DATA VALIDATION
# ==========================================

def validate_employee_data(df):

    if df.empty:
        raise ValueError("No employee records found.")

    missing_columns = [
        column
        for column in REQUIRED_FIELDS
        if column not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing required columns: {missing_columns}"
        )

    if df["employee_id"].isna().any():
        raise ValueError(
            "Some employee records have no employee ID."
        )

    if df["employee_id"].astype(str).str.strip().duplicated().any():
        raise ValueError("Duplicate employee IDs found.")


# ==========================================
# EMPLOYEE SAFE VALUE CONVERSION
# ==========================================

def get_safe_value(value):

    if pd.isna(value):
        return None

    value = str(value).strip()

    if not value or value.lower() in {"nan", "none", "null"}:
        return None

    return value


# ==========================================
# CONVERT EMPLOYEE RECORDS INTO DOCUMENTS
# ==========================================

def convert_records_to_text(df):

    documents = []

    for _, row in df.iterrows():

        employee_details = []

        for column in SAFE_EMPLOYEE_FIELDS:

            if column not in df.columns:
                continue

            value = get_safe_value(row[column])

            if value is None:
                continue

            formatted_column = column.replace("_", " ").title()

            employee_details.append(
                f"{formatted_column}: {value}"
            )

        documents.append("\n".join(employee_details))

    return documents


# ==========================================
# CREATE EMPLOYEE METADATA
# ==========================================

def create_metadata(row):

    metadata = {
        "source": COLLECTION_SOURCE,
        "record_type": "employee",
        "schema_version": "1"
    }

    employee_id = get_safe_value(row["employee_id"])

    if employee_id is None:
        raise ValueError("Employee ID cannot be empty.")

    metadata["employee_id"] = employee_id

    metadata_fields = [
        "department",
        "designation",
        "reporting_manager_id",
        "employment_status",
        "work_location"
    ]

    for field in metadata_fields:

        if field not in row.index:
            continue

        value = get_safe_value(row[field])

        if value is not None:
            metadata[field] = value

    return metadata


# ==========================================
# EMPLOYEE VECTOR STORE CREATION
# ==========================================

def main():

    print("\n" + "=" * 50)
    print("REFLEX EMPLOYEE VECTOR STORE")
    print("=" * 50)

    print("\n[1/6] Loading employee records...")

    df = load_employee_records()

    print("Total records loaded:", len(df))

    print("\nActual database columns:")
    print(df.columns.tolist())

    print("\n[2/6] Validating employee records...")

    validate_employee_data(df)

    print("\n[3/6] Creating safe employee documents...")

    documents = convert_records_to_text(df)

    if not documents or any(not doc.strip() for doc in documents):
        raise ValueError(
            "One or more employee documents are empty."
        )

    print("Total documents created:", len(documents))

    print("\n[4/6] Generating embeddings...")

    embedding_model = EmbeddingModel()

    embeddings = embedding_model.generate_embeddings(documents)

    if len(embeddings) != len(documents):
        raise ValueError(
            "Embedding count does not match document count."
        )

    print("\n[5/6] Creating IDs and metadata...")

    ids = [
        f"employee_{str(row['employee_id']).strip()}"
        for _, row in df.iterrows()
    ]

    if len(ids) != len(set(ids)):
        raise ValueError("Duplicate vector document IDs found.")

    metadatas = [
        create_metadata(row)
        for _, row in df.iterrows()
    ]

    print("\n[6/6] Connecting to ChromaDB...")

    vector_db = VectorDatabase()

    print("\nRemoving previous employee CSV documents...")

    # Only employee CSV documents are deleted.
    vector_db.collection.delete(
        where={"source": COLLECTION_SOURCE}
    )

    print("\nStoring employee documents...")

    for start in range(0, len(documents), BATCH_SIZE):

        end = min(start + BATCH_SIZE, len(documents))

        vector_db.add_documents(
            documents[start:end],
            embeddings[start:end],
            ids[start:end],
            metadatas[start:end]
        )

        print(
            f"Stored {end}/{len(documents)} employee records"
        )

    print("\n" + "=" * 50)
    print("EMPLOYEE VECTOR STORE VERIFICATION")
    print("=" * 50)

    print(
        "Total employee documents:",
        vector_db.get_total_documents("employee")
    )

    print("\nSample employee document:")
    print(documents[0])

    print("\nSample metadata:")
    print(metadatas[0])

    print("\nEmployee vector store created successfully!")


# ==========================================
# COMPANY DOCUMENT EXTRACTION
# ==========================================

def extract_company_document(document_path):

    document = load_docx(document_path)

    extracted_blocks = []

    current_section = "General"

    # Read paragraphs and tables in their original document order.
    for block in document.element.body.iterchildren():

        if block.tag.endswith("}p"):

            paragraph = Paragraph(block, document)

            text = paragraph.text.strip()

            if not text:
                continue

            style_name = ""

            if paragraph.style:
                style_name = paragraph.style.name or ""

            # Detect section headings.
            if style_name.lower().startswith("heading"):

                current_section = text

            extracted_blocks.append({
                "text": text,
                "section": current_section
            })

        elif block.tag.endswith("}tbl"):

            table = Table(block, document)

            for row in table.rows:

                cells = [
                    cell.text.strip().replace("\n", " ")
                    for cell in row.cells
                ]

                cells = [
                    cell for cell in cells if cell
                ]

                if cells:

                    extracted_blocks.append({
                        "text": " | ".join(cells),
                        "section": current_section
                    })

    return extracted_blocks


# ==========================================
# COMPANY TEXT CHUNKING
# ==========================================

def split_text_into_chunks(
    text,
    chunk_size=CHUNK_SIZE,
    overlap=CHUNK_OVERLAP
):

    chunks = []

    text = text.strip()

    if not text:
        return chunks

    start = 0

    while start < len(text):

        end = min(start + chunk_size, len(text))

        # Prefer splitting at a word boundary.
        if end < len(text):

            split_position = text.rfind(
                " ",
                start + chunk_size // 2,
                end
            )

            if split_position > start:
                end = split_position

        chunk = text[start:end].strip()

        if chunk:
            chunks.append(chunk)

        if end >= len(text):
            break

        start = max(end - overlap, start + 1)

    return chunks


def create_company_chunks(extracted_blocks):

    section_groups = {}

    for block in extracted_blocks:

        section = block["section"]
        text = block["text"]

        section_groups.setdefault(section, []).append(text)

    company_chunks = []

    for section, texts in section_groups.items():

        section_text = "\n\n".join(texts)

        chunks = split_text_into_chunks(section_text)

        for chunk in chunks:

            company_chunks.append({
                "text": chunk,
                "section": section
            })

    return company_chunks


# ==========================================
# COMPANY METADATA
# ==========================================

def create_company_metadata(
    file_name,
    section,
    chunk_index
):

    return {
        "source": COMPANY_SOURCE,
        "record_type": "company",
        "schema_version": "1",
        "file_name": file_name,
        "section": section,
        "chunk_index": chunk_index
    }


# ==========================================
# COMPANY VECTOR STORE INGESTION
# ==========================================

def ingest_company_document():

    print("\n" + "=" * 50)
    print("REFLEX COMPANY KNOWLEDGE INGESTION")
    print("=" * 50)

    # Step 1: Check document.
    print("\n[1/6] Checking company document...")

    if not COMPANY_DOCUMENT_PATH.exists():

        raise FileNotFoundError(
            "\nCompany document not found.\n"
            f"Expected location: {COMPANY_DOCUMENT_PATH}"
        )

    file_name = COMPANY_DOCUMENT_PATH.name

    print("Document:", file_name)

    # Step 2: Extract content.
    print("\n[2/6] Extracting document content...")

    extracted_blocks = extract_company_document(
        COMPANY_DOCUMENT_PATH
    )

    if not extracted_blocks:
        raise ValueError(
            "No readable content found in the DOCX document."
        )

    print("Extracted content blocks:", len(extracted_blocks))

    # Step 3: Create chunks.
    print("\n[3/6] Creating document chunks...")

    company_chunks = create_company_chunks(
        extracted_blocks
    )

    if not company_chunks:
        raise ValueError("No company chunks were created.")

    documents = [
        item["text"]
        for item in company_chunks
    ]

    print("Total company chunks:", len(documents))

    # Step 4: Generate embeddings.
    print("\n[4/6] Generating company embeddings...")

    embedding_model = EmbeddingModel()

    embeddings = embedding_model.generate_embeddings(
        documents
    )

    if len(embeddings) != len(documents):
        raise ValueError(
            "Company embedding count does not match chunk count."
        )

    # Step 5: Create IDs and metadata.
    print("\n[5/6] Creating company IDs and metadata...")

    ids = []
    metadatas = []

    for index, item in enumerate(company_chunks):

        unique_content = (
            f"{file_name}|"
            f"{item['section']}|"
            f"{index}|"
            f"{item['text']}"
        )

        content_hash = hashlib.sha256(
            unique_content.encode("utf-8")
        ).hexdigest()

        ids.append(f"company_{content_hash}")

        metadatas.append(
            create_company_metadata(
                file_name=file_name,
                section=item["section"],
                chunk_index=index
            )
        )

    # Step 6: Store only in company collection.
    print("\n[6/6] Connecting to company collection...")

    vector_db = VectorDatabase()

    company_collection = vector_db.get_collection("company")

    print("\nStoring company chunks...")

    for start in range(0, len(documents), BATCH_SIZE):

        end = min(start + BATCH_SIZE, len(documents))

        vector_db.add_documents(
            documents[start:end],
            embeddings[start:end],
            ids[start:end],
            metadatas[start:end],
            collection_name="company"
        )

        print(
            f"Stored {end}/{len(documents)} company chunks"
        )

    # Remove outdated chunks belonging to this document.
    # Employee collection is never accessed for deletion.
    existing = company_collection.get(
        where={
            "$and": [
                {"source": COMPANY_SOURCE},
                {"file_name": file_name}
            ]
        },
        include=["metadatas"]
    )

    existing_ids = set(existing.get("ids", []))
    current_ids = set(ids)

    stale_ids = list(existing_ids - current_ids)

    if stale_ids:

        company_collection.delete(ids=stale_ids)

        print(
            "Removed outdated company chunks:",
            len(stale_ids)
        )

    # Verification.
    print("\n" + "=" * 50)
    print("COMPANY VECTOR STORE VERIFICATION")
    print("=" * 50)

    print(
        "Total company documents:",
        vector_db.get_total_documents("company")
    )

    print(
        "Total employee documents:",
        vector_db.get_total_documents("employee")
    )

    print("\nSample company chunk:")
    print(documents[0])

    print("\nSample company metadata:")
    print(metadatas[0])

    print("\nCompany document ingestion completed successfully!")


# ==========================================
# PROGRAM ENTRY POINT
# ==========================================

if __name__ == "__main__":

    # Explicitly select company ingestion.
    # Default behavior remains employee ingestion.

    if len(sys.argv) > 1 and sys.argv[1].lower() == "company":

        ingest_company_document()

    else:

        main()
