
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
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            cursor.execute(query, parameters)

            return [dict(row) for row in cursor.fetchall()]

        finally:
            conn.close()

    def get_columns(self):

        results = self.execute_query(
            "PRAGMA table_info(employees)"
        )

        return [row["name"] for row in results]

    def get_employee_count(self):

        results = self.execute_query(
            "SELECT COUNT(*) AS total FROM employees"
        )

        return results[0]["total"]

    def get_employee_count_by_role(self, role):

        results = self.execute_query(
            """
            SELECT COUNT(*) AS total
            FROM employees
            WHERE role = ? COLLATE NOCASE
            """,
            (role,)
        )

        return results[0]["total"]

    def get_employees_by_role(self, role):

        return self.execute_query(
            """
            SELECT *
            FROM employees
            WHERE role = ? COLLATE NOCASE
            """,
            (role,)
        )

    def get_salary_summary(self):

        columns = self.get_columns()

        if "salary" not in columns:
            return None

        results = self.execute_query(
            """
            SELECT
                COUNT(salary) AS salary_count,
                SUM(CAST(salary AS REAL)) AS total_salary,
                AVG(CAST(salary AS REAL)) AS average_salary,
                MAX(CAST(salary AS REAL)) AS maximum_salary,
                MIN(CAST(salary AS REAL)) AS minimum_salary
            FROM employees
            WHERE salary IS NOT NULL
            AND TRIM(CAST(salary AS TEXT)) != ''
            """
        )

        return results[0]

    def get_employees_by_salary(
        self,
        operator,
        amount,
        limit=20,
        offset=0
    ):

        allowed_operators = [">", "<", ">=", "<="]

        if operator not in allowed_operators:
            raise ValueError(
                "Invalid salary comparison operator."
            )

        if not isinstance(limit, int) or limit <= 0:
            raise ValueError("Limit must be a positive integer.")

        if not isinstance(offset, int) or offset < 0:
            raise ValueError("Offset cannot be negative.")

        columns = self.get_columns()

        if "salary" not in columns:
            return {
                "total": 0,
                "records": []
            }

        # Get total matching employees
        count_query = f"""
            SELECT COUNT(*) AS total
            FROM employees
            WHERE CAST(salary AS REAL) {operator} ?
        """

        count_results = self.execute_query(
            count_query,
            (amount,)
        )

        total = count_results[0]["total"]

        # Get only the requested page of employees
        data_query = f"""
            SELECT *
            FROM employees
            WHERE CAST(salary AS REAL) {operator} ?
            ORDER BY CAST(salary AS REAL) DESC
            LIMIT ? OFFSET ?
        """

        records = self.execute_query(
            data_query,
            (amount, limit, offset)
        )

        return {
            "total": total,
            "records": records
        }

    def find_employee_by_name(self, name):

        columns = self.get_columns()

        if not {"first_name", "last_name"}.issubset(columns):
            return []

        name_parts = name.strip().split()

        if len(name_parts) < 2:
            return []

        first_name = name_parts[0]
        last_name = " ".join(name_parts[1:])

        return self.execute_query(
            """
            SELECT *
            FROM employees
            WHERE first_name = ? COLLATE NOCASE
            AND last_name = ? COLLATE NOCASE
            """,
            (first_name, last_name)
        )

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
            return []

        query = f'SELECT * FROM employees WHERE "{id_column}" = ?'

        return self.execute_query(query, (employee_id,))


if __name__ == "__main__":

    employee_db = EmployeeSQL()

    print("Total employees:")
    print(employee_db.get_employee_count())

    print("\nDatabase columns:")
    print(employee_db.get_columns())

    print("\nSalary summary:")
    print(employee_db.get_salary_summary())

    print("\nManager count:")
    print(employee_db.get_employee_count_by_role("Manager"))

    print("\nEmployees earning more than 50000:")

    salary_results = employee_db.get_employees_by_salary(
        operator=">",
        amount=50000,
        limit=20
    )

    print("Total matching employees:", salary_results["total"])
    print("Records displayed:", len(salary_results["records"]))

    for employee in salary_results["records"]:
        print(
            employee.get("index"),
            employee.get("first_name"),
            employee.get("last_name"),
            employee.get("role"),
            employee.get("salary")
        )
