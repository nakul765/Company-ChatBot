
from auth.authentication import Authentication
from auth.permissions import Permissions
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

    # Validate the user's role
    user_role = Permissions.normalize_role(user["role"])

    if user_role is None:
        print("\nAccess denied: Invalid user role.")
        return

    print("\nLogin successful!")
    print("Welcome:", user["username"])
    print("Your role:", user_role)

    # Display available permissions
    user_permissions = Permissions.get_permissions(user_role)

    print("\nYour available permissions:")

    for permission in sorted(user_permissions):
        print(" -", permission)

    # Initialize AI chatbot
    chatbot = RAGLLM(
        user_role=user_role,
        employee_id=user["employee_id"]
    )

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

        try:
            answer = chatbot.generate_answer(query)
            print("\nAI:", answer)

        except Exception as error:
            print("\nAn error occurred while processing your query.")
            print("Error:", error)


if __name__ == "__main__":
    main()
