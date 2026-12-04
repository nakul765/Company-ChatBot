
import re


class QueryRouter:

    def route(self, query):
        query_lower = query.lower().strip()

        # Employee count questions
        count_keywords = [
            "how many employees",
            "total employees",
            "employee count",
            "number of employees"
        ]

        if any(word in query_lower for word in count_keywords):
            return {
                "intent": "count_employees",
                "source": "sql",
                "filter": None
            }

        # Role-based employee search
        role_patterns = {
            "HR": r"\bhr\b",
            "Sales": r"\bsales\b",
            "Manager": r"\bmanagers?\b"
        }

        for role, pattern in role_patterns.items():
            if re.search(pattern, query_lower):
                return {
                    "intent": "role_search",
                    "source": "rag",
                    "filter": {"role": role}
                }

        # Default route
        return {
            "intent": "general",
            "source": "rag",
            "filter": None
        }


if __name__ == "__main__":

    router = QueryRouter()

    test_queries = [
        "How many employees are there?",
        "Find HR employees",
        "Show me Sales employees",
        "Find all managers",
        "Tell me about employees"
    ]

    for query in test_queries:
        result = router.route(query)

        print("\nQuestion:", query)
        print("Routing:", result)
