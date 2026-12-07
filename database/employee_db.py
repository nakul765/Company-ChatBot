
import sqlite3
import pandas as pd
from pathlib import Path


# ==========================================
# PROJECT PATHS
# ==========================================

BASE_DIR = Path(__file__).resolve().parents[1]

CSV_PATH = BASE_DIR / "data" / "DataBase.csv"
DB_PATH = BASE_DIR / "database" / "hr_database.db"

TABLE_NAME = "employees"


# ==========================================
# DATABASE CONNECTION
# ==========================================

def get_connection():

    DB_PATH.parent.mkdir(parents=True, exist_ok=True)

    return sqlite3.connect(DB_PATH)


# ==========================================
# CREATE DATABASE
# ==========================================

def create_database():

    # Check CSV file
    if not CSV_PATH.exists():
        raise FileNotFoundError(
            f"Cleaned employee CSV not found: {CSV_PATH}"
        )

    # Load employee data
    df = pd.read_csv(CSV_PATH)

    # Remove accidental spaces from column names
    df.columns = df.columns.str.strip()

    # Required columns
    required_columns = [
        "first_name",
        "last_name",
        "email",
        "salary"
    ]

    missing_columns = [
        column for column in required_columns
        if column not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing required CSV columns: {missing_columns}"
        )

    # Add login password column if it doesn't exist
    if "login_password" not in df.columns:
        df["login_password"] = ""

    # Check important values
    if df["email"].isna().any():
        raise ValueError("Some employee records have missing emails.")

    if df["email"].duplicated().any():
        raise ValueError("Duplicate employee email addresses found.")

    # Connect to database
    conn = get_connection()

    try:

        # Import all employee records into one table
        df.to_sql(
            TABLE_NAME,
            conn,
            if_exists="replace",
            index=False
        )

        print("\nDatabase created successfully!")

        print(f"Table name: {TABLE_NAME}")
        print(f"Total employees inserted: {len(df)}")

        print("Login password column: Available")

    finally:
        conn.close()


# ==========================================
# GET EMPLOYEE COUNT
# ==========================================

def get_employee_count():

    conn = get_connection()

    try:

        cursor = conn.cursor()

        cursor.execute(
            f"SELECT COUNT(*) FROM {TABLE_NAME}"
        )

        result = cursor.fetchone()

        return result[0]

    finally:
        conn.close()


# ==========================================
# GET TABLE COLUMNS
# ==========================================

def get_table_columns():

    conn = get_connection()

    try:

        cursor = conn.cursor()

        cursor.execute(
            f"PRAGMA table_info({TABLE_NAME})"
        )

        columns = cursor.fetchall()

        return [column[1] for column in columns]

    finally:
        conn.close()


# ==========================================
# GET SAMPLE EMPLOYEES
# ==========================================

def get_sample_employees():

    conn = get_connection()

    try:

        df = pd.read_sql_query(
            f"SELECT * FROM {TABLE_NAME} LIMIT 5",
            conn
        )

        return df

    finally:
        conn.close()


# ==========================================
# LOAD ALL EMPLOYEE RECORDS
# ==========================================

def load_employee_records():

    conn = get_connection()

    try:

        df = pd.read_sql_query(
            f"SELECT * FROM {TABLE_NAME}",
            conn
        )

        return df

    finally:
        conn.close()


# ==========================================
# MAIN
# ==========================================

def main():

    create_database()

    print("\nDATABASE VERIFICATION")
    print("=" * 40)

    print("Employee count:", get_employee_count())

    print("\nDatabase columns:")
    print(get_table_columns())

    print("\nSample employee records:")
    print(get_sample_employees())


if __name__ == "__main__":
    main()
