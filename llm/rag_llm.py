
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
        self.user_role = user_role.lower()

        self.model_name = "qwen2.5:3b"

        print("Company AI system initialized successfully!")

    def generate_answer(self, query):

        route = self.router.route(query)

        intent = route["intent"]
        source = route["source"]
        metadata_filter = route.get("filter")

        # Permission checking
        if intent == "count_employees":
            required_permission = "view_employee_count"

        elif intent == "role_search":
            required_permission = "search_employees"

        else:
            required_permission = "view_employee_details"

        if not self.permissions.has_permission(
            self.user_role,
            required_permission
        ):
            return "Access denied. You do not have permission to access this information."

        context = ""

        # SQL processing
        if source == "sql":

            if intent == "count_employees":
                count = self.sql.get_employee_count()
                context = f"Total employees: {count}"

        # RAG processing
        elif source == "rag":

            context = self.retriever.retrieve_context(
                query=query,
                top_k=5,
                where=metadata_filter
            )

        history = self.memory.get_history()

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

        messages.extend(history)

        messages.append({
            "role": "user",
            "content": query
        })

        response = ollama.chat(
            model=self.model_name,
            messages=messages
        )

        answer = response["message"]["content"]

        self.memory.add_message("user", query)
        self.memory.add_message("assistant", answer)

        return answer
