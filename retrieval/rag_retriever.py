
from retrieval.embedding_model import EmbeddingModel
from database.vector_db import VectorDatabase


class RAGRetriever:

    def __init__(self):
        self.embedding_model = EmbeddingModel()
        self.vector_db = VectorDatabase()

    def retrieve(self, query, top_k=5, where=None):
        """
        Retrieve relevant employee documents.

        where:
            Optional ChromaDB metadata filter.
            Example: {"role": "HR"}
        """

        query_embedding = self.embedding_model.generate_embeddings(
            [query]
        )[0]

        results = self.vector_db.search(
            query_embedding=query_embedding,
            n_results=top_k,
            where=where
        )

        return results

    def retrieve_context(self, query, top_k=5, where=None):
        results = self.retrieve(
            query=query,
            top_k=top_k,
            where=where
        )

        documents = results.get("documents", [[]])[0]

        if not documents:
            return "No relevant employee records found."

        context = "\n\n".join(documents)

        return context


if __name__ == "__main__":

    retriever = RAGRetriever()

    print("\nTesting HR role filtering...\n")

    context = retriever.retrieve_context(
        query="Find employees with HR role",
        top_k=5,
        where={"role": "HR"}
    )

    print(context)
