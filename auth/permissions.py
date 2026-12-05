
class Permissions:

    ROLE_PERMISSIONS = {
        "admin": [
            "view_employee_count",
            "view_employee_details",
            "search_employees",
            "view_salary",
            "view_department_data",
            "view_company_documents",
            "view_company_policies",
            "view_project_information",
            "manage_users",
            "manage_roles",
            "manage_permissions",
            "view_audit_logs"
        ],

        "manager": [
            "view_employee_count",
            "view_team_details",
            "search_team_members",
            "view_department_data",
            "view_company_documents",
            "view_company_policies",
            "view_project_information"
        ],

        "hr": [
            "view_employee_count",
            "view_employee_details",
            "search_employees",
            "view_salary",
            "view_department_data",
            "view_company_documents",
            "view_company_policies"
        ],

        "employee": [
            "view_own_profile",
            "view_company_documents",
            "view_company_policies",
            "view_assigned_project_information"
        ]
    }

    @staticmethod
    def normalize_role(role):
        if not isinstance(role, str):
            return None

        role = role.strip().lower()

        if role not in Permissions.ROLE_PERMISSIONS:
            return None

        return role

    @staticmethod
    def get_permissions(role):
        role = Permissions.normalize_role(role)

        if role is None:
            return []

        return Permissions.ROLE_PERMISSIONS[role].copy()

    @staticmethod
    def has_permission(role, permission):
        return permission in Permissions.get_permissions(role)

    @staticmethod
    def is_valid_role(role):
        return Permissions.normalize_role(role) is not None
