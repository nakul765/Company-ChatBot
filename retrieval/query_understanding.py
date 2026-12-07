
import json
import ollama


class QueryUnderstanding:

    def __init__(self, model_name="qwen2.5:3b"):

        self.model_name = model_name

        self.allowed_intents = [
            "count_employees",
            "role_count",
            "role_search",
            "department_count",
            "department_search",
            "salary_total",
            "salary_average",
            "salary_max",
            "salary_min",
            "salary_summary",
            "salary_filter",
            "employee_lookup",
            "employee_salary",
            "employee_email",
            "company_information",
            "general"
        ]

        self.allowed_roles = [
            "admin",
            "hr",
            "manager",
            "employee"
        ]

    def understand(self, query):

        if not isinstance(query, str) or not query.strip():
            return {
                "intent": "general",
                "source": "rag"
            }

        system_prompt = """
You are the query understanding component of REFLEX,
an internal company AI chatbot.

Understand the user's question and classify its intent.

Return ONLY valid JSON.

AVAILABLE INTENTS:

1. count_employees
Questions asking for the total number of employees.

2. role_count
Questions asking how many employees have a particular
company login role.

3. role_search
Questions asking to find employees with a particular
company login role.

4. department_count
Questions asking how many employees work in a department.

5. department_search
Questions asking to find employees working in a department.

6. salary_total
Questions asking for the total salary amount.

7. salary_average
Questions asking for average salary.

8. salary_max
Questions asking for the highest salary.

9. salary_min
Questions asking for the lowest salary.

10. salary_summary
General salary statistics questions.

11. salary_filter
Questions filtering employees by salary amount.

12. employee_lookup
Questions asking for information about a named employee.

13. employee_salary
Questions asking for a named employee's salary.

14. employee_email
Questions asking for a named employee's email.

15. company_information
Questions about the company's business, services,
products, background, policies or projects.

16. general
Questions that do not match the above operations.

RETURN THESE JSON FIELDS:

{
    "intent": "intent_name",
    "role": null,
    "department": null,
    "name": null,
    "amount": null,
    "operator": null
}

IMPORTANT CLASSIFICATION RULES:

LOGIN ROLES:

The only valid company login roles are:
- Admin
- HR
- Manager
- Employee

Use role_count or role_search ONLY when the user
explicitly asks about one of these login roles.

DEPARTMENTS:

Departments include:
- Sales
- Marketing
- Support
- Customer Support
- Finance
- IT
- Human Resources

Use department_count or department_search when
the user asks about employees in a department.

Never classify Sales, Marketing, Support, Finance,
or IT as login roles.

If the user asks:
"Find employees in Sales"

Return:
department_search with department "Sales".

If the user asks:
"Find all managers"

Return:
role_search with role "Manager".

SALARY RULES:

For salary_filter, extract the amount and comparison operator.

- More than, above, over, greater than: >
- At least: >=
- Less than, below, under: <
- At most: <=

Return amount as a number without currency symbols.

OTHER RULES:

- Do not invent employee names.
- Extract a name only when the user asks about a named employee.
- Extract a department only for department-related requests.
- Extract a role only for login-role requests.
- If information is missing, return null.
- Do not execute database queries.
- Do not make permission decisions.
- Do not answer the user's question.
"""

        try:

            response = ollama.chat(
                model=self.model_name,
                format="json",
                messages=[
                    {
                        "role": "system",
                        "content": system_prompt
                    },
                    {
                        "role": "user",
                        "content": query
                    }
                ]
            )

            raw_response = response["message"]["content"]

            result = json.loads(raw_response)

            intent = result.get("intent", "general")

            if intent not in self.allowed_intents:
                intent = "general"

            route = {
                "intent": intent,
                "source": self.get_source(intent)
            }

            # Login role extraction
            if intent in ["role_count", "role_search"]:

                role = result.get("role")

                if (
                    isinstance(role, str)
                    and role.strip().lower() in self.allowed_roles
                ):

                    role_name = role.strip().lower()

                    if role_name == "hr":
                        route["role"] = "HR"
                    else:
                        route["role"] = role_name.title()

                else:

                    return {
                        "intent": "general",
                        "source": "rag"
                    }

            # Department extraction
            if intent in [
                "department_count",
                "department_search"
            ]:

                department = result.get("department")

                if isinstance(department, str) and department.strip():

                    route["department"] = department.strip()

                else:

                    return {
                        "intent": "general",
                        "source": "rag"
                    }

            # Employee name extraction
            if intent in [
                "employee_lookup",
                "employee_salary",
                "employee_email"
            ]:

                name = result.get("name")

                if isinstance(name, str) and name.strip():

                    route["name"] = name.strip()

            # Salary filter extraction
            if intent == "salary_filter":

                amount = result.get("amount")
                operator = result.get("operator")

                if (
                    isinstance(amount, (int, float))
                    and not isinstance(amount, bool)
                    and operator in [">", ">=", "<", "<="]
                ):

                    route["amount"] = float(amount)
                    route["operator"] = operator

                else:

                    return {
                        "intent": "general",
                        "source": "rag"
                    }

            return route

        except (json.JSONDecodeError, KeyError, TypeError) as error:

            print("Query understanding error:", error)

            return {
                "intent": "general",
                "source": "rag"
            }

        except Exception as error:

            print("Ollama query understanding error:", error)

            return {
                "intent": "general",
                "source": "rag"
            }

    def get_source(self, intent):

        sql_intents = [
            "count_employees",
            "role_count",
            "role_search",
            "department_count",
            "department_search",
            "salary_total",
            "salary_average",
            "salary_max",
            "salary_min",
            "salary_summary",
            "salary_filter",
            "employee_lookup",
            "employee_salary",
            "employee_email"
        ]

        if intent in sql_intents:
            return "sql"

        return "rag"


if __name__ == "__main__":

    understanding = QueryUnderstanding()

    test_queries = [

        # Employee count
        "How many people work in our company?",

        # Login role tests
        "Find all managers.",
        "How many employees have the HR login role?",

        # Department tests
        "Find employees who work in Sales.",
        "How many employees work in Marketing?",
        "Show me everyone from the Support department.",

        # Salary tests
        "What is the average salary of our workforce?",
        "Show employees earning more than 50000.",

        # Employee lookup
        "Tell me the email address of Chhaya Parmar.",

        # Company information
        "What kind of business does our organization operate?",
        "Can you explain what services we provide?",
        "Tell me about our company leave policy."
    ]

    for query in test_queries:

        print("\n" + "=" * 60)

        print("Question:", query)

        result = understanding.understand(query)

        print("Understanding:", result)
