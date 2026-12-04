
import sqlite3
import hashlib
import secrets
import hmac
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parents[1]
DB_PATH = BASE_DIR / "database" / "hr_database.db"

PASSWORD_ITERATIONS = 200_000


class Authentication:

    def __init__(self):
        self.create_users_table()
        self.create_default_users()

    def get_connection(self):
        return sqlite3.connect(DB_PATH)

    def hash_password(self, password, salt=None):

        if salt is None:
            salt = secrets.token_hex(16)

        password_hash = hashlib.pbkdf2_hmac(
            "sha256",
            password.encode("utf-8"),
            salt.encode("utf-8"),
            PASSWORD_ITERATIONS
        ).hex()

        return password_hash, salt

    def create_users_table(self):

        with self.get_connection() as connection:
            cursor = connection.cursor()

            cursor.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    username TEXT UNIQUE NOT NULL,
                    password_hash TEXT NOT NULL,
                    salt TEXT NOT NULL,
                    role TEXT NOT NULL
                )
            """)

    def create_user(self, username, password, role):

        password_hash, salt = self.hash_password(password)

        try:
            with self.get_connection() as connection:
                cursor = connection.cursor()

                cursor.execute("""
                    INSERT INTO users
                    (username, password_hash, salt, role)
                    VALUES (?, ?, ?, ?)
                """, (username, password_hash, salt, role))

            return True

        except sqlite3.IntegrityError:
            return False

    def create_default_users(self):

        default_users = [
            ("admin", "admin123", "admin"),
            ("manager", "manager123", "manager"),
            ("hr", "hr123", "hr"),
            ("employee", "employee123", "employee")
        ]

        for username, password, role in default_users:
            self.create_user(username, password, role)

    def verify_login(self, username, password):

        with self.get_connection() as connection:
            cursor = connection.cursor()

            cursor.execute("""
                SELECT username, password_hash, salt, role
                FROM users
                WHERE username = ?
            """, (username,))

            user = cursor.fetchone()

        if user is None:
            return None

        stored_username, stored_hash, salt, role = user

        entered_hash, _ = self.hash_password(password, salt)

        if hmac.compare_digest(stored_hash, entered_hash):

            return {
                "username": stored_username,
                "role": role
            }

        return None


if __name__ == "__main__":

    auth = Authentication()

    print("\nAuthentication module initialized.")

    username = input("Username: ").strip()
    password = input("Password: ")

    user = auth.verify_login(username, password)

    if user:
        print("\nLogin successful!")
        print("Username:", user["username"])
        print("Role:", user["role"])
    else:
        print("\nInvalid username or password.")
