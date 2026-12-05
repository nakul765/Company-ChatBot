
from retrieval.query_router import QueryRouter
from retrieval.rag_retriever import RAGRetriever
from database.sql_queries import EmployeeSQL
from memory.conversation_memory import ConversationMemory
from auth.permissions import Permissions

import ollama


class RAGLLM:

    def __init__(self, user_role="employee"):

        self.router = QueryRouter()
        self.retriever = RAGRetriever()
        self.sql = EmployeeSQL()
        self.memory = ConversationMemory()
        self.permissions = Permissions()

        self.user_role = Permissions.normalize_role(user_role)

        if self.user_role is None:
            raise ValueError("Invalid user role.")

        self.model_name = "qwen2.5:3b"

        print("Company AI system initialized successfully!")

    def save_history(self, query, answer):

        self.memory.add_message("user", query)
        self.memory.add_message("assistant", answer)

    def format_records(self, records):

        if not records:
            return "No matching employee records found."

        output = []

        for position, record in enumerate(records, start=1):

            index = record.get("index", "N/A")

            first_name = record.get("first_name", "")
            last_name = record.get("last_name", "")

            name = f"{first_name} {last_name}".strip()

            role = record.get("role", "N/A")
            salary = record.get("salary", "N/A")

            output.append(
                f"\nEmployee {position}:"
                f"\nIndex: {index}"
                f"\nName: {name}"
                f"\nRole: {role}"
                f"\nSalary: {salary}"
            )

        return "\n".join(output)

    def format_employee_matches(self, records, field):

        if not records:
            return "No matching employee records found."

        output = []

        for record in records:

            index = record.get("index", "N/A")

            name = (
                f"{record.get('first_name', '')} "
                f"{record.get('last_name', '')}"
            ).strip()

            role = record.get("role", "N/A")
            value = record.get(field)

            if value is not None:
                output.append(
                    f"Name: {name}\n"
                    f"Index: {index}\n"
                    f"Role: {role}\n"
                    f"{field.replace('_', ' ').title()}: {value}"
                )

        return (
            "\n\n".join(output)
            if output
            else f"{field.replace('_', ' ').title()} information is unavailable."
        )

    def get_general_permission(self, query):

        query_lower = query.lower()

        # Company policy questions
        if any(word in query_lower for word in [
            "policy",
            "policies",
            "leave rules",
            "company rules"
        ]):
            return "view_company_policies"

        # Company document questions
        if any(word in query_lower for word in [
            "document",
            "documents",
            "company files"
        ]):
            return "view_company_documents"

        # Department questions
        if any(word in query_lower for word in [
            "department",
            "departments"
        ]):
            return "view_department_data"

        # Project questions
        if any(word in query_lower for word in [
            "project",
            "projects"
        ]):
            return "view_project_information"

        # Default general employee information
        return "view_employee_details"

    def is_company_information_query(self, query):

        company_permission = self.get_general_permission(query)

        return company_permission in [
            "view_company_policies",
            "view_company_documents",
            "view_department_data",
            "view_project_information"
        ]

    def process_sql_query(self, route):

        intent = route["intent"]

        if intent == "count_employees":

            count = self.sql.get_employee_count()

            return f"The company has {count:,} employees."

        if intent == "role_count":

            role = route["role"]

            count = self.sql.get_employee_count_by_role(role)

            return (
                f"There are {count:,} employees "
                f"with the role of {role}."
            )

        if intent == "role_search":

            role = route["role"]

            total = self.sql.get_employee_count_by_role(role)

            records = self.sql.get_employees_by_role(role)

            displayed_records = records[:20]

            if not records:
                return f"No employees found with the role of {role}."

            return (
                f"Total employees with role {role}: {total:,}\n"
                f"Showing first {len(displayed_records)} employees:\n"
                f"{self.format_records(displayed_records)}"
            )

        if intent in [
            "salary_total",
            "salary_average",
            "salary_max",
            "salary_min",
            "salary_summary"
        ]:

            summary = self.sql.get_salary_summary()

            if not summary or not summary["salary_count"]:
                return "Salary information is not available."

            if intent == "salary_total":

                return (
                    "The total salary of all employees is "
                    f"{summary['total_salary']:,.2f}."
                )

            if intent == "salary_average":

                return (
                    "The average employee salary is "
                    f"{summary['average_salary']:,.2f}."
                )

            if intent == "salary_max":

                return (
                    "The highest employee salary is "
                    f"{summary['maximum_salary']:,.2f}."
                )

            if intent == "salary_min":

                return (
                    "The lowest employee salary is "
                    f"{summary['minimum_salary']:,.2f}."
                )

            return (
                f"Salary records found: {summary['salary_count']:,}\n"
                f"Total salary: {summary['total_salary']:,.2f}\n"
                f"Average salary: {summary['average_salary']:,.2f}\n"
                f"Highest salary: {summary['maximum_salary']:,.2f}\n"
                f"Lowest salary: {summary['minimum_salary']:,.2f}"
            )

        if intent == "salary_filter":

            results = self.sql.get_employees_by_salary(
                operator=route["operator"],
                amount=route["amount"],
                limit=20,
                offset=0
            )

            total = results["total"]
            records = results["records"]

            if not records:
                return "No employees found matching that salary condition."

            operator_text = {
                ">": "more than",
                "<": "less than",
                ">=": "at least",
                "<=": "at most"
            }

            condition = operator_text.get(
                route["operator"],
                route["operator"]
            )

            return (
                f"Employees earning {condition} "
                f"{route['amount']:,.0f}:\n"
                f"Total matching employees: {total:,}\n"
                f"Showing first {len(records)} employees:\n"
                f"{self.format_records(records)}"
            )

        if intent in [
            "employee_lookup",
            "employee_salary",
            "employee_email"
        ]:

            records = self.sql.find_employee_by_name(
                route["name"]
            )

            if not records:
                return (
                    f"No employee found with the name "
                    f"{route['name']}."
                )

            if intent == "employee_salary":

                return self.format_employee_matches(
                    records,
                    "salary"
                )

            if intent == "employee_email":

                return self.format_employee_matches(
                    records,
                    "email"
                )

            return self.format_records(records)

        return None

    def generate_answer(self, query):

        route = self.router.route(query)

        intent = route["intent"]
        source = route["source"]

        permission_map = {
            "count_employees": "view_employee_count",
            "role_count": "view_employee_count",
            "role_search": "search_employees",
            "salary_total": "view_salary",
            "salary_average": "view_salary",
            "salary_max": "view_salary",
            "salary_min": "view_salary",
            "salary_summary": "view_salary",
            "salary_filter": "view_salary",
            "employee_salary": "view_salary",
            "employee_email": "view_employee_details",
            "employee_lookup": "view_employee_details"
        }

        # Determine the permission required for the query.
        if intent == "general":

            required_permission = self.get_general_permission(query)

        else:

            required_permission = permission_map.get(intent)

        if required_permission is None:
            return "Unsupported query."

        # Check role permission.
        if not self.permissions.has_permission(
            self.user_role,
            required_permission
        ):
            return (
                "Access denied. You do not have permission "
                "to access this information."
            )

        # Company information is not currently stored.
        # Check permission first, then return an honest response.
        if intent == "general" and self.is_company_information_query(query):

            answer = (
                "No relevant company information is currently available. "
                "Company policy, department or project documents "
                "have not been added to the knowledge base yet."
            )

            self.save_history(query, answer)

            return answer

        # Exact SQL answers
        if source == "sql":

            try:

                answer = self.process_sql_query(route)

                if answer is not None:
                    self.save_history(query, answer)
                    return answer

            except Exception as error:

                print("SQL error:", error)

                return (
                    "Unable to retrieve accurate company data from SQL."
                )

        # RAG processing for employee records
        try:

            context = self.retriever.retrieve_context(
                query=query,
                top_k=5,
                where=route.get("filter"),
                user_role=self.user_role
            )

        except PermissionError:

            return (
                "Access denied. You are not authorized "
                "to retrieve these records."
            )

        except Exception as error:

            print("Retrieval error:", error)

            return "Unable to retrieve company information."

        messages = [
            {
                "role": "system",
                "content": (
                    "You are a company AI assistant. "
                    "Answer only using the provided company information. "
                    "Never invent employee information. "
                    "If information is unavailable, say so.\n\n"
                    f"Company Data:\n{context}"
                )
            }
        ]

        messages.extend(self.memory.get_history())

        messages.append({
            "role": "user",
            "content": query
        })

        try:

            response = ollama.chat(
                model=self.model_name,
                messages=messages
            )

            answer = response["message"]["content"]

            self.save_history(query, answer)

            return answer

        except Exception as error:

            print("LLM error:", error)

            return (
                "Unable to generate an answer. Please check Ollama."
            )
