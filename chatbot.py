
from ollama import chat


class HRChatbot:

    def __init__(self):

        self.model = "qwen2.5:3b"

        self.messages = [
            {
                "role": "system",
                "content": (
                    "You are an intelligent HR Management Assistant. "
                    "You help users with employee management and HR-related "
                    "questions. Be professional, friendly and concise. "
                    "Do not invent employee information."
                )
            }
        ]

    def get_response(self, user_input):

        self.messages.append({
            "role": "user",
            "content": user_input
        })

        response = chat(
            model=self.model,
            messages=self.messages
        )

        assistant_response = response.message.content

        self.messages.append({
            "role": "assistant",
            "content": assistant_response
        })

        return assistant_response


    def start(self):

        print("=" * 45)
        print("       HR MANAGEMENT AI CHATBOT")
        print("=" * 45)

        print(f"Model: {self.model}")
        print("Status: Connected")

        print("\nChatbot: Hello! How can I help you today?")
        print("\nType 'exit' to close the chatbot.")

        while True:

            user_input = input("\nYou: ").strip()

            if user_input.lower() in ["exit", "quit", "bye"]:
                print("\nChatbot: Goodbye!")
                break

            if not user_input:
                print("Chatbot: Please enter a message.")
                continue

            try:

                print("\nAI: ", end="", flush=True)

                response = self.get_response(user_input)

                print(response)

            except Exception as e:

                print(f"\nError: {e}")
