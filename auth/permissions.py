
class Permissions:

    ROLE_PERMISSIONS = {

        "admin": [
            "view_employee_count",
            "view_employee_details",
            "search_employees",
            "view_salary"
        ],

        "manager": [
            "view_employee_count",
            "view_employee_details",
            "search_employees"
        ],

        "hr": [
            "view_employee_count",
            "view_employee_details",
            "search_employees"
        ],

        "employee": [
            "view_employee_count"
        ]
    }

    @staticmethod
    def get_permissions(role):

        return Permissions.ROLE_PERMISSIONS.get(
            role.lower(), []
        )

    @staticmethod
    def has_permission(role, permission):

        permissions = Permissions.get_permissions(role)

        return permission in permissions


if __name__ == "__main__":

    roles = ["admin", "manager", "hr", "employee"]

    for role in roles:

        print(f"\nRole: {role}")

        permissions = Permissions.get_permissions(role)

        for permission in permissions:
            print(" -", permission)
