
import re


class QueryClassifier:

    def __init__(self):

        self.intent_keywords = {

            "count_employees": [
                "how many employees",
                "total employees",
                "employee count",
                "number of employees",
                "count employees"
            ],

            "department_search": [
                "department",
                "employees in",
                "working in",
                "from department"
            ],

            "skills_search": [
                "skills",
                "skill",
                "developer",
                "programmer",
                "expert in",
                "experience with",
                "know python",
                "know java"
            ],

            "employee_lookup": [
                "employee details",
                "employee information",
                "find employee",
                "show employee",
                "search employee",
                "employee id"
            ],

        }


    def classify(self, query):

        query = query.lower().strip()

        if not query:
            return "unknown"

        # Check employee count questions
        for keyword in self.intent_keywords["count_employees"]:

            if keyword in query:
                return "count_employees"


        # Check department-related questions
        for keyword in self.intent_keywords["department_search"]:

            if keyword in query:
                return "department_search"


        # Check skill-related questions
        for keyword in self.intent_keywords["skills_search"]:

            if keyword in query:
                return "skills_search"


        # Check employee lookup questions
        for keyword in self.intent_keywords["employee_lookup"]:

            if keyword in query:
                return "employee_lookup"


        # Detect employee IDs such as EMP101
        if re.search(r"\b[A-Z]{2,5}\d+\b", query, re.IGNORECASE):
            return "employee_lookup"


        # General HR questions
        hr_keywords = [
            "human resource",
            "hr management",
            "recruitment",
            "training",
            "performance management",
            "workplace"
        ]

        for keyword in hr_keywords:

            if keyword in query:
                return "general_hr"


        return "unknown"


if __name__ == "__main__":

    classifier = QueryClassifier()

    print("HR Query Understanding System")
    print("=" * 40)

    while True:

        user_query = input("\nEnter your question: ").strip()

        if user_query.lower() in ["exit", "quit"]:
            break

        intent = classifier.classify(user_query)

        print("\nDetected Query Type:", intent)
