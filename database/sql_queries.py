
import sqlite3
from pathlib import Path

from auth.permissions import Permissions


# ==========================================
# DATABASE PATH
# ==========================================

BASE_DIR = Path(__file__).resolve().parents[1]
DB_PATH = BASE_DIR / "database" / "hr_database.db"


# ==========================================
# EMPLOYEE SQL
# ==========================================

class EmployeeSQL:

    def __init__(self):

        self.db_path = DB_PATH
        self.permissions = Permissions()

    # ======================================
    # DATABASE CONNECTION
    # ======================================

    def execute_query(self, query, parameters=()):

        conn = sqlite3.connect(self.db_path)

        try:

            conn.row_factory = sqlite3.Row

            cursor = conn.cursor()
            cursor.execute(query, parameters)

            return [
                dict(row)
                for row in cursor.fetchall()
            ]

        finally:
            conn.close()

    # ======================================
    # PERMISSION CHECK
    # ======================================

    def require_permission(self, user_role, permission):

        role = Permissions.normalize_role(user_role)

        if role is None:
            raise PermissionError("Invalid user role.")

        if not self.permissions.has_permission(
            role,
            permission
        ):
            raise PermissionError(
                f"Role '{role}' cannot perform this operation."
            )

        return role

    # ======================================
    # GET DATABASE COLUMNS
    # ======================================

    def get_columns(self):

        results = self.execute_query(
            "PRAGMA table_info(employees)"
        )

        return [
            row["name"]
            for row in results
        ]

    # ======================================
    # EMPLOYEE COUNT
    # ======================================

    def get_employee_count(
        self,
        user_role,
        employee_id=None
    ):

        role = self.require_permission(
            user_role,
            "view_employee_count"
        )

        if role in ["admin", "hr"]:

            query = """
                SELECT COUNT(*) AS total
                FROM employees
            """

            parameters = ()

        elif role == "manager":

            if not employee_id:
                raise PermissionError(
                    "Manager employee ID is required."
                )

            query = """
                SELECT COUNT(*) AS total
                FROM employees
                WHERE reporting_manager_id = ?
            """

            parameters = (employee_id,)

        else:

            raise PermissionError(
                "You cannot view employee counts."
            )

        results = self.execute_query(
            query,
            parameters
        )

        return results[0]["total"]

    # ======================================
    # EMPLOYEE COUNT BY LOGIN ROLE
    # ======================================

    def get_employee_count_by_role(
        self,
        role,
        user_role,
        employee_id=None
    ):

        login_role = self.require_permission(
            user_role,
            "view_employee_count"
        )

        if login_role in ["admin", "hr"]:

            query = """
                SELECT COUNT(*) AS total
                FROM employees
                WHERE login_role = ? COLLATE NOCASE
            """

            parameters = (role,)

        elif login_role == "manager":

            if not employee_id:
                raise PermissionError(
                    "Manager employee ID is required."
                )

            query = """
                SELECT COUNT(*) AS total
                FROM employees
                WHERE login_role = ? COLLATE NOCASE
                AND reporting_manager_id = ?
            """

            parameters = (role, employee_id)

        else:

            raise PermissionError(
                "You cannot search employee roles."
            )

        results = self.execute_query(
            query,
            parameters
        )

        return results[0]["total"]

    # ======================================
    # EMPLOYEES BY LOGIN ROLE
    # ======================================

    def get_employees_by_role(
        self,
        role,
        user_role,
        employee_id=None
    ):

        normalized_role = Permissions.normalize_role(user_role)

        if normalized_role in ["admin", "hr"]:
            permission = "search_employees"
        elif normalized_role == "manager":
            permission = "search_team_members"
        else:
            raise PermissionError(
                "You cannot search employee records."
            )

        login_role = self.require_permission(
            normalized_role,
            permission
        )

        if login_role in ["admin", "hr"]:

            query = """
                SELECT
                    employee_id,
                    first_name,
                    last_name,
                    department,
                    designation,
                    employment_status,
                    reporting_manager_id
                FROM employees
                WHERE login_role = ? COLLATE NOCASE
                ORDER BY employee_id
            """

            parameters = (role,)

        elif login_role == "manager":

            if not employee_id:
                raise PermissionError(
                    "Manager employee ID is required."
                )

            query = """
                SELECT
                    employee_id,
                    first_name,
                    last_name,
                    department,
                    designation,
                    employment_status,
                    reporting_manager_id
                FROM employees
                WHERE login_role = ? COLLATE NOCASE
                AND reporting_manager_id = ?
                ORDER BY employee_id
            """

            parameters = (role, employee_id)

        else:

            raise PermissionError(
                "You cannot search employee records."
            )

        return self.execute_query(
            query,
            parameters
        )

    # ======================================
    # DEPARTMENT EMPLOYEE COUNT
    # ======================================

    def get_department_count(
        self,
        department,
        user_role,
        employee_id=None
    ):

        role = self.require_permission(
            user_role,
            "view_department_data"
        )

        if not isinstance(department, str) or not department.strip():
            raise ValueError("A valid department is required.")

        if role in ["admin", "hr"]:

            query = """
                SELECT COUNT(*) AS total
                FROM employees
                WHERE department = ? COLLATE NOCASE
            """

            parameters = (department.strip(),)

        elif role == "manager":

            if not employee_id:
                raise PermissionError(
                    "Manager employee ID is required."
                )

            query = """
                SELECT COUNT(*) AS total
                FROM employees
                WHERE department = ? COLLATE NOCASE
                AND reporting_manager_id = ?
            """

            parameters = (
                department.strip(),
                employee_id
            )

        else:

            raise PermissionError(
                "You cannot view department employee counts."
            )

        results = self.execute_query(
            query,
            parameters
        )

        return results[0]["total"]

    # ======================================
    # EMPLOYEES BY DEPARTMENT
    # ======================================

    def get_employees_by_department(
        self,
        department,
        user_role,
        employee_id=None
    ):

        role = self.require_permission(
            user_role,
            "view_department_data"
        )

        if not isinstance(department, str) or not department.strip():
            raise ValueError("A valid department is required.")

        if role in ["admin", "hr"]:

            query = """
                SELECT
                    employee_id,
                    first_name,
                    last_name,
                    department,
                    designation,
                    employment_status,
                    reporting_manager_id
                FROM employees
                WHERE department = ? COLLATE NOCASE
                ORDER BY employee_id
            """

            parameters = (department.strip(),)

        elif role == "manager":

            if not employee_id:
                raise PermissionError(
                    "Manager employee ID is required."
                )

            query = """
                SELECT
                    employee_id,
                    first_name,
                    last_name,
                    department,
                    designation,
                    employment_status,
                    reporting_manager_id
                FROM employees
                WHERE department = ? COLLATE NOCASE
                AND reporting_manager_id = ?
                ORDER BY employee_id
            """

            parameters = (
                department.strip(),
                employee_id
            )

        else:

            raise PermissionError(
                "You cannot search department employee records."
            )

        return self.execute_query(
            query,
            parameters
        )

    # ======================================
    # SALARY SUMMARY
    # ======================================

    def get_salary_summary(self, user_role):

        self.require_permission(
            user_role,
            "view_salary"
        )

        query = """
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

        results = self.execute_query(query)

        return results[0]

    # ======================================
    # EMPLOYEES BY SALARY
    # ======================================

    def get_employees_by_salary(
        self,
        operator,
        amount,
        user_role,
        limit=20,
        offset=0
    ):

        self.require_permission(
            user_role,
            "view_salary"
        )

        allowed_operators = [
            ">", "<", ">=", "<="
        ]

        if operator not in allowed_operators:
            raise ValueError(
                "Invalid salary comparison operator."
            )

        if not isinstance(limit, int) or limit <= 0:
            raise ValueError(
                "Limit must be a positive integer."
            )

        if not isinstance(offset, int) or offset < 0:
            raise ValueError(
                "Offset cannot be negative."
            )

        count_query = f"""
            SELECT COUNT(*) AS total
            FROM employees
            WHERE CAST(salary AS REAL) {operator} ?
        """

        count_results = self.execute_query(
            count_query,
            (amount,)
        )

        data_query = f"""
            SELECT
                employee_id,
                first_name,
                last_name,
                department,
                designation,
                salary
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
            "total": count_results[0]["total"],
            "records": records
        }

    # ======================================
    # FIND EMPLOYEE BY NAME
    # ======================================

    def find_employee_by_name(
        self,
        name,
        user_role,
        employee_id=None
    ):

        role = Permissions.normalize_role(user_role)

        if role in ["admin", "hr"]:

            self.require_permission(
                role,
                "view_employee_details"
            )

        elif role == "manager":

            self.require_permission(
                role,
                "view_team_details"
            )

            if not employee_id:
                raise PermissionError(
                    "Manager employee ID is required."
                )

        elif role == "employee":

            raise PermissionError(
                "Employees can only view their own profile."
            )

        else:

            raise PermissionError(
                "Invalid user role."
            )

        name_parts = name.strip().split()

        if len(name_parts) < 2:
            return []

        first_name = name_parts[0]
        last_name = " ".join(name_parts[1:])

        query = """
            SELECT
                employee_id,
                first_name,
                last_name,
                department,
                designation,
                employment_status
            FROM employees
            WHERE first_name = ? COLLATE NOCASE
            AND last_name = ? COLLATE NOCASE
        """

        parameters = [
            first_name,
            last_name
        ]

        if role == "manager":

            query += """
                AND reporting_manager_id = ?
            """

            parameters.append(employee_id)

        query += " ORDER BY employee_id"

        return self.execute_query(
            query,
            tuple(parameters)
        )

    # ======================================
    # FIND EMPLOYEE BY ID
    # ======================================

    def find_employee_by_id(
        self,
        target_employee_id,
        user_role,
        employee_id=None
    ):

        role = Permissions.normalize_role(user_role)

        if role in ["admin", "hr"]:

            self.require_permission(
                role,
                "view_employee_details"
            )

            query = """
                SELECT
                    employee_id,
                    first_name,
                    last_name,
                    email,
                    department,
                    designation,
                    employment_status
                FROM employees
                WHERE employee_id = ?
            """

            parameters = (target_employee_id,)

        elif role == "manager":

            self.require_permission(
                role,
                "view_team_details"
            )

            if not employee_id:
                raise PermissionError(
                    "Manager employee ID is required."
                )

            query = """
                SELECT
                    employee_id,
                    first_name,
                    last_name,
                    department,
                    designation,
                    employment_status
                FROM employees
                WHERE employee_id = ?
                AND reporting_manager_id = ?
            """

            parameters = (
                target_employee_id,
                employee_id
            )

        elif role == "employee":

            self.require_permission(
                role,
                "view_own_profile"
            )

            if target_employee_id != employee_id:
                raise PermissionError(
                    "Employees can only access their own records."
                )

            query = """
                SELECT
                    employee_id,
                    first_name,
                    last_name,
                    department,
                    designation,
                    employment_status
                FROM employees
                WHERE employee_id = ?
            """

            parameters = (employee_id,)

        else:

            raise PermissionError(
                "Invalid user role."
            )

        return self.execute_query(
            query,
            parameters
        )

    # ======================================
    # GET OWN EMPLOYEE PROFILE
    # ======================================

    def get_own_profile(self, employee_id, user_role):

        self.require_permission(
            user_role,
            "view_own_profile"
        )

        if not employee_id:
            raise PermissionError(
                "Authenticated employee ID is required."
            )

        query = """
            SELECT
                employee_id,
                first_name,
                last_name,
                email,
                department,
                designation,
                employment_type,
                employment_status,
                joining_date,
                reporting_manager_id,
                work_location,
                work_mode,
                skills,
                experience_years,
                education,
                certifications
            FROM employees
            WHERE employee_id = ?
        """

        return self.execute_query(
            query,
            (employee_id,)
        )


# ==========================================
# BASIC DATABASE TEST
# ==========================================

if __name__ == "__main__":

    employee_db = EmployeeSQL()

    print("\nSQL SECURITY TEST")
    print("=" * 40)

    print(
        "Admin employee count:",
        employee_db.get_employee_count("admin")
    )

    print(
        "HR employee count:",
        employee_db.get_employee_count("hr")
    )

    print(
        "Admin salary summary:",
        employee_db.get_salary_summary("admin")
    )

    print(
        "Employee own profile:",
        employee_db.get_own_profile(
            "EMP00008",
            "employee"
        )
    )

    # Department tests
    print(
        "\nSales department count:",
        employee_db.get_department_count(
            "Sales",
            "admin"
        )
    )

    print(
        "\nFirst Sales employees:",
        employee_db.get_employees_by_department(
            "Sales",
            "admin"
        )[:5]
    )

    try:

        employee_db.get_salary_summary("employee")

    except PermissionError as error:

        print("\nExpected access denial:")
        print(error)

    try:

        employee_db.get_department_count(
            "Sales",
            "employee"
        )

    except PermissionError as error:

        print("\nExpected department access denial:")
        print(error)
