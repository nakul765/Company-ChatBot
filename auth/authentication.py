
import sqlite3
from pathlib import Path


# ==========================================
# PROJECT PATHS
# ==========================================

BASE_DIR = Path(__file__).resolve().parents[1]
DB_PATH = BASE_DIR / "database" / "hr_database.db"


# ==========================================
# AUTHENTICATION
# ==========================================

class Authentication:

    def __init__(self):
        pass

    def get_connection(self):
        return sqlite3.connect(DB_PATH)

    # ======================================
    # VERIFY LOGIN
    # ======================================

    def verify_login(self, email, password):

        email = email.strip().lower()

        if not email or not password:
            return None

        with self.get_connection() as connection:

            cursor = connection.cursor()

            cursor.execute("""
                SELECT
                    employee_id,
                    first_name,
                    last_name,
                    email,
                    login_role,
                    account_status
                FROM employees
                WHERE LOWER(email) = ?
                AND login_password = ?
            """, (email, password))

            employee = cursor.fetchone()

        if employee is None:
            return None

        (
            employee_id,
            first_name,
            last_name,
            email,
            role,
            account_status
        ) = employee

        # Reject inactive accounts
        if str(account_status).strip().lower() != "active":
            return None

        return {
            "employee_id": employee_id,
            "username": email,
            "email": email,
            "first_name": first_name,
            "last_name": last_name,
            "role": role
        }


# ==========================================
# TEST AUTHENTICATION
# ==========================================

if __name__ == "__main__":

    auth = Authentication()

    print("\nREFLEX LOGIN SYSTEM")
    print("=" * 35)

    email = input("Email: ").strip()
    password = input("Password: ")

    user = auth.verify_login(email, password)

    if user:

        print("\nLogin successful!")

        print("Employee ID:", user["employee_id"])
        print("Name:", user["first_name"], user["last_name"])
        print("Email:", user["email"])
        print("Role:", user["role"])

    else:

        print("\nInvalid email or password.")
