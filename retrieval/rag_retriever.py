
from retrieval.embedding_model import EmbeddingModel
from database.vector_db import VectorDatabase


class RAGRetriever:

    def __init__(self):

        self.embedding_model = EmbeddingModel()
        self.vector_db = VectorDatabase()

    def retrieve(self, query, top_k=5, where=None, user_role=None):

        role = (
            user_role.strip().lower()
            if isinstance(user_role, str)
            else None
        )

        # Employee records are restricted to Admin and HR.
        if role not in ["admin", "hr"]:

            raise PermissionError(
                "Your role is not authorized to retrieve employee records."
            )

        query_embedding = self.embedding_model.generate_embeddings(
            [query]
        )[0]

        return self.vector_db.search(
            query_embedding=query_embedding,
            n_results=top_k,
            where=where
        )

    def retrieve_context(self, query, top_k=5, where=None, user_role=None):

        results = self.retrieve(
            query=query,
            top_k=top_k,
            where=where,
            user_role=user_role
        )

        documents = results.get("documents", [[]])[0]

        if not documents:
            return "No relevant employee records found."

        return "\n\n".join(documents)


if __name__ == "__main__":

    retriever = RAGRetriever()

    try:

        context = retriever.retrieve_context(
            query="Find HR employees",
            top_k=5,
            where={"role": "HR"},
            user_role="hr"
        )

        print(context)

    except PermissionError as error:

        print("Access denied:", error)
