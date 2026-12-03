
from llm.rag_llm import RAGLLM


def run_tests():

    print("=" * 50)
    print("       HR CHATBOT TESTING")
    print("=" * 50)

    chatbot = RAGLLM()

    test_questions = [

        "How many employees are there?",

        "Find employees who know Python.",

        "Find employees working in the HR department.",

        "Show employee EMP101.",

        "What is human resource management?"

    ]

    for index, question in enumerate(test_questions, start=1):

        print("\n" + "=" * 50)

        print(f"TEST CASE {index}")

        print("=" * 50)

        print("\nQuestion:", question)

        try:

            answer = chatbot.generate_answer(question)

            print("\nChatbot Answer:")

            print(answer)

            print("\nStatus: PASSED")

        except Exception as error:

            print("\nStatus: FAILED")

            print("Error:", error)


if __name__ == "__main__":

    run_tests()
