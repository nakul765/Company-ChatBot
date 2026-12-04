
from auth.authentication import Authentication
from llm.rag_llm import RAGLLM  


def main():

    print("\n===================================")
    print("       COMPANY AI CHATBOT")
    print("===================================")

    # Initialize authentication
    auth = Authentication()

    # Login system
    print("\nPlease login to continue.")

    username = input("Username: ").strip()
    password = input("Password: ")

    user = auth.verify_login(username, password)

    if user is None:
        print("\nInvalid username or password.")
        return

    print("\nLogin successful!")
    print("Welcome:", user["username"])
    print("Your role:", user["role"])

    # Initialize AI chatbot
    chatbot = RAGLLM(user_role=user["role"])

    print("\nCompany AI Assistant is ready!")
    print("Type 'exit' to quit.")
    print("-----------------------------------")

    while True:

        query = input("\nYou: ").strip()

        if query.lower() in ["exit", "quit"]:
            print("\nThank you for using Company AI Chatbot.")
            break

        if not query:
            continue

        answer = chatbot.generate_answer(query)

        print("\nAI:", answer)


if __name__ == "__main__":
    main()
