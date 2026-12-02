
from retrieval.embedding_model import EmbeddingModel
from database.vector_db import VectorDatabase


class RAGRetriever:

    def __init__(self):

        print("Initializing RAG Retriever...")

        self.embedding_model = EmbeddingModel()

        self.vector_db = VectorDatabase()

        print("RAG Retriever initialized successfully!")

    def retrieve(self, query, top_k=5):

        # Step 1: Convert user query into embedding
        query_embedding = (
            self.embedding_model.generate_single_embedding(query)
        )

        # Step 2: Search ChromaDB
        results = self.vector_db.search(
            query_embedding,
            n_results=top_k
        )

        # Step 3: Extract retrieved documents
        documents = results["documents"][0]

        metadatas = results["metadatas"][0]

        distances = results["distances"][0]

        # Step 4: Build retrieved information
        retrieved_data = []

        for index, document in enumerate(documents):

            retrieved_data.append({

                "document": document,

                "metadata": metadatas[index],

                "distance": distances[index]

            })

        return retrieved_data

    def build_context(self, retrieved_data):

        if not retrieved_data:

            return "No relevant employee information was found."

        context = ""

        for index, item in enumerate(retrieved_data):

            context += f"\nEmployee Record {index + 1}\n"

            context += item["document"]

            context += "\n"

        return context

    def retrieve_context(self, query, top_k=5):

        retrieved_data = self.retrieve(
            query,
            top_k
        )

        context = self.build_context(retrieved_data)

        return context


if __name__ == "__main__":

    retriever = RAGRetriever()

    user_query = input("\nEnter your search query: ")

    results = retriever.retrieve(
        user_query,
        top_k=5
    )

    print("\nRetrieved Employee Records")
    print("=" * 50)

    for index, item in enumerate(results):

        print(f"\nResult {index + 1}")

        print(item["document"])

        print(
            f"Cosine Distance: {item['distance']:.4f}"
        )

    print("\nFinal Retrieved Context")
    print("=" * 50)

    print(retriever.build_context(results))
