
import re


class QueryRouter:

    COUNT_KEYWORDS = [
        "how many employees",
        "total employees",
        "employee count",
        "number of employees",
        "count employees",
        "how many people work"
    ]

    ROLE_PATTERNS = {
        "HR": r"\bhr\b|human resources",
        "Sales": r"\bsales\b",
        "Manager": r"\bmanagers?\b",
        "Support": r"\bsupport\b",
        "Marketing": r"\bmarketing\b",
        "Employee": r"\brole\s+(?:of\s+)?employees?\b|\bemployees?\s+role\b"
    }

    def extract_employee_name(self, query):

        patterns = [
            r"(?:of|for|named|name is)\s+([A-Za-z]+(?:\s+[A-Za-z]+){1,2})(?:\?|\.|$)",
            r"employee\s+([A-Za-z]+(?:\s+[A-Za-z]+){1,2})(?:\?|\.|$)"
        ]

        for pattern in patterns:

            match = re.search(pattern, query, re.IGNORECASE)

            if match:
                return match.group(1).strip()

        return None

    def route(self, query):

        query_lower = query.lower().strip()

        if not query_lower:
            return {
                "intent": "general",
                "source": "rag",
                "filter": None
            }

        # Salary comparison
        salary_match = re.search(
            r"(?:more than|above|greater than|over|at least|>=)\s*₹?\s*([\d,]+)",
            query_lower
        )

        if salary_match:

            amount = float(salary_match.group(1).replace(",", ""))
            operator = ">=" if "at least" in query_lower else ">"

            return {
                "intent": "salary_filter",
                "source": "sql",
                "amount": amount,
                "operator": operator
            }

        salary_match = re.search(
            r"(?:less than|below|under|lower than|at most|<=)\s*₹?\s*([\d,]+)",
            query_lower
        )

        if salary_match:

            amount = float(salary_match.group(1).replace(",", ""))
            operator = "<=" if "at most" in query_lower else "<"

            return {
                "intent": "salary_filter",
                "source": "sql",
                "amount": amount,
                "operator": operator
            }

        # Salary statistics
        if "salary" in query_lower or "salaries" in query_lower:

            if any(word in query_lower for word in [
                "average", "avg", "mean"
            ]):
                intent = "salary_average"

            elif any(word in query_lower for word in [
                "maximum", "highest", "highest paid", "max"
            ]):
                intent = "salary_max"

            elif any(word in query_lower for word in [
                "minimum", "lowest", "least paid", "min"
            ]):
                intent = "salary_min"

            elif any(word in query_lower for word in [
                "total", "sum"
            ]):
                intent = "salary_total"

            else:
                name = self.extract_employee_name(query)

                if name:
                    if "email" in query_lower:
                        return {
                            "intent": "employee_email",
                            "source": "sql",
                            "name": name
                        }

                    return {
                        "intent": "employee_salary",
                        "source": "sql",
                        "name": name
                    }

                intent = "salary_summary"

            return {
                "intent": intent,
                "source": "sql"
            }

        # Email or employee details
        name = self.extract_employee_name(query)

        if name:

            if "email" in query_lower:
                intent = "employee_email"
            else:
                intent = "employee_lookup"

            return {
                "intent": intent,
                "source": "sql",
                "name": name
            }

        # Role-based employee count/search
        role_count_question = any(
            word in query_lower
            for word in [
                "how many",
                "count",
                "number of",
                "total number"
            ]
        )

        for role, pattern in self.ROLE_PATTERNS.items():

            if re.search(pattern, query_lower):

                if role_count_question:
                    return {
                        "intent": "role_count",
                        "source": "sql",
                        "role": role
                    }

                return {
                    "intent": "role_search",
                    "source": "sql",
                    "role": role
                }

        # General employee count
        if any(
            keyword in query_lower
            for keyword in self.COUNT_KEYWORDS
        ):
            return {
                "intent": "count_employees",
                "source": "sql"
            }

        # General company questions
        return {
            "intent": "general",
            "source": "rag",
            "filter": None
        }


if __name__ == "__main__":

    router = QueryRouter()

    test_queries = [
        "How many employees are there?",
        "How many employees have the role of Manager?",
        "How many employees have the role of Employee?",
        "How many employees work in Sales?",
        "How many employees are in Marketing?",
        "Find all HR employees",
        "Find all Support employees",
        "What is the average salary?",
        "Find employees earning more than 50000",
        "What is the email address of Chhaya Parmar?",
        "Tell me about company policies"
    ]

    for query in test_queries:

        print("\nQuestion:", query)
        print("Routing:", router.route(query))
