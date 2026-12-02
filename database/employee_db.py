
import sqlite3
import pandas as pd
from pathlib import Path


# Project paths
BASE_DIR = Path(__file__).resolve().parents[1]

CSV_PATH = BASE_DIR / "data" / "Employee_cleaned.csv"

DB_PATH = BASE_DIR / "database" / "hr_database.db"


def create_database():

    # Check CSV file
    if not CSV_PATH.exists():
        raise FileNotFoundError(
            f"Cleaned employee CSV not found: {CSV_PATH}"
        )

    # Load cleaned employee data
    df = pd.read_csv(CSV_PATH)

    # Connect to SQLite database
    conn = sqlite3.connect(DB_PATH)

    try:

        # Create employees table and insert records
        df.to_sql(
            "employees",
            conn,
            if_exists="replace",
            index=False
        )

        print("\nDatabase created successfully!")

        print(f"Total employees inserted: {len(df)}")

    finally:
        conn.close()


def get_employee_count():

    conn = sqlite3.connect(DB_PATH)

    try:

        cursor = conn.cursor()

        cursor.execute(
            "SELECT COUNT(*) FROM employees"
        )

        result = cursor.fetchone()

        return result[0]

    finally:
        conn.close()


def get_table_columns():

    conn = sqlite3.connect(DB_PATH)

    try:

        cursor = conn.cursor()

        cursor.execute(
            "PRAGMA table_info(employees)"
        )

        columns = cursor.fetchall()

        return [column[1] for column in columns]

    finally:
        conn.close()


def get_sample_employees():

    conn = sqlite3.connect(DB_PATH)

    try:

        df = pd.read_sql_query(
            "SELECT * FROM employees LIMIT 5",
            conn
        )

        return df

    finally:
        conn.close()

    
def load_employee_records():

    conn = sqlite3.connect(DB_PATH)

    try:

        df = pd.read_sql_query(
            "SELECT * FROM employees",
            conn
        )

        return df

    finally:
        conn.close()



def main():

    create_database()

    print("\nDatabase verification")

    print("----------------------------")

    print("Employee count:", get_employee_count())

    print("\nDatabase columns:")

    print(get_table_columns())

    print("\nSample employee records:")

    print(get_sample_employees())


if __name__ == "__main__":
    main()
