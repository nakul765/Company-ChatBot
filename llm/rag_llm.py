
from ollama import chat

from retrieval.query_router import QueryRouter
from memory.conversation_memory import ConversationMemory


class RAGLLM:

    def __init__(self):

        print("Initializing HR AI Chatbot...")

        self.model = "qwen2.5:3b"

        self.router = QueryRouter()

        self.memory = ConversationMemory(
            max_messages=10
        )

        self.system_prompt = """
You are an intelligent HR Management Assistant.

Your responsibilities:

1. Answer employee-related questions using the provided database context.
2. Never invent employee details.
3. If the database does not contain the requested information,
   clearly say that it was not found.
4. Answer general HR questions using your general knowledge.
5. Understand follow-up questions using conversation history.
6. Give simple, clear and professional answers.

Always respect the information provided in the context.
"""

        print("HR AI Chatbot initialized successfully!")


    def generate_answer(self, user_query):

        # Step 1: Understand and route the question
        result = self.router.route(user_query)

        source = result["source"]

        context = result["context"]

        print(f"\nData Source: {source}")

        # Step 2: Add user message to memory
        self.memory.add_message(
            "user",
            user_query
        )

        # Step 3: Prepare Qwen messages
        messages = [

            {
                "role": "system",
                "content": self.system_prompt
            },

            {
                "role": "system",
                "content": f"""
Data source: {source}

Relevant information:

{context}
"""
            }

        ]

        messages.extend(
            self.memory.get_history()
        )

        # Step 4: Generate answer
        response = chat(

            model=self.model,

            messages=messages

        )

        answer = response.message.content

        # Step 5: Save assistant response
        self.memory.add_message(
            "assistant",
            answer
        )

        return answer


    def start(self):

        print("\n" + "=" * 50)

        print("       HR MANAGEMENT AI CHATBOT")

        print("=" * 50)

        print("Model:", self.model)

        print("Type 'exit' to close.")

        print("Type 'clear' to clear memory.")

        while True:

            user_query = input("\nYou: ").strip()

            if user_query.lower() in [
                "exit",
                "quit",
                "bye"
            ]:

                print("\nGoodbye!")

                break

            if user_query.lower() == "clear":

                self.memory.clear_memory()

                print("\nConversation memory cleared!")

                continue

            if not user_query:
                continue

            try:

                answer = self.generate_answer(
                    user_query
                )

                print("\nAI:", answer)

            except Exception as error:

                print("\nError:", error)


if __name__ == "__main__":

    chatbot = RAGLLM()

    chatbot.start()
