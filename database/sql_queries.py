
import sqlite3
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parents[1]

DB_PATH = BASE_DIR / "database" / "hr_database.db"


class EmployeeSQL:

    def __init__(self):

        self.db_path = DB_PATH


    def execute_query(self, query, parameters=()):

        conn = sqlite3.connect(self.db_path)

        try:

            cursor = conn.cursor()

            cursor.execute(query, parameters)

            return cursor.fetchall()

        finally:

            conn.close()


    def get_columns(self):

        results = self.execute_query(
            "PRAGMA table_info(employees)"
        )

        return [row[1] for row in results]


    def get_employee_count(self):

        results = self.execute_query(
            "SELECT COUNT(*) FROM employees"
        )

        return results[0][0]


    def find_employee_by_id(self, employee_id):

        columns = self.get_columns()

        possible_id_columns = [
            "employee_id",
            "emp_id",
            "id"
        ]

        id_column = next(
            (
                column for column in possible_id_columns
                if column in columns
            ),
            None
        )

        if not id_column:
            return "No employee ID column found in database."

        # Column name comes only from the database schema.
        query = f'SELECT * FROM employees WHERE "{id_column}" = ?'

        results = self.execute_query(
            query,
            (employee_id,)
        )

        if not results:
            return "No employee found with that ID."

        return {
            "columns": columns,
            "records": results
        }


if __name__ == "__main__":

    employee_db = EmployeeSQL()

    print("Total employees:")
    print(employee_db.get_employee_count())

    print("\nDatabase columns:")
    print(employee_db.get_columns())
