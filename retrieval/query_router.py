
import re

from retrieval.query_classifier import QueryClassifier
from retrieval.rag_retriever import RAGRetriever
from database.sql_queries import EmployeeSQL


class QueryRouter:

    def __init__(self):

        self.classifier = QueryClassifier()

        self.retriever = RAGRetriever()

        self.employee_sql = EmployeeSQL()


    def route(self, user_query):

        intent = self.classifier.classify(user_query)

        print(f"\nDetected Intent: {intent}")

        # Route 1: Employee count
        if intent == "count_employees":

            count = self.employee_sql.get_employee_count()

            return {
                "source": "SQL",
                "intent": intent,
                "context": f"Total employees: {count}"
            }


        # Route 2: Employee ID lookup
        if intent == "employee_lookup":

            match = re.search(
                r"\b[A-Z]{2,5}\d+\b",
                user_query,
                re.IGNORECASE
            )

            if match:

                employee_id = match.group(0)

                result = self.employee_sql.find_employee_by_id(
                    employee_id
                )

                return {
                    "source": "SQL",
                    "intent": intent,
                    "context": str(result)
                }


        # Route 3: Semantic employee search
        if intent in [
            "skills_search",
            "department_search"
        ]:

            context = self.retriever.retrieve_context(
                user_query,
                top_k=5
            )

            return {
                "source": "RAG",
                "intent": intent,
                "context": context
            }


        # Route 4: Other questions
        return {
            "source": "GENERAL",
            "intent": intent,
            "context": "No employee database context retrieved."
        }


if __name__ == "__main__":

    router = QueryRouter()

    print("HR Query Router")
    print("=" * 40)

    while True:

        question = input("\nYou: ").strip()

        if question.lower() in ["exit", "quit"]:
            break

        result = router.route(question)

        print("\nData Source:", result["source"])

        print("\nRetrieved Context:")

        print(result["context"])
