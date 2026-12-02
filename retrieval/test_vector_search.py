
from retrieval.embedding_model import EmbeddingModel
from database.vector_db import VectorDatabase


def main():

    # Load embedding model
    embedding_model = EmbeddingModel()

    # Connect to vector database
    vector_db = VectorDatabase()

    # User query
    query = "Find employees working in the HR department"

    print("\nUser Query:", query)

    # Convert query into embedding
    query_embedding = embedding_model.generate_single_embedding(
        query
    )

    # Search similar employee records
    results = vector_db.search(
        query_embedding,
        n_results=5
    )

    print("\nRelevant Employee Records")
    print("=" * 50)

    for index, document in enumerate(
        results["documents"][0]
    ):

        distance = results["distances"][0][index]

        print(f"\nResult {index + 1}")
        print("-" * 30)

        print(document)

        print(f"\nCosine distance: {distance:.4f}")


if __name__ == "__main__":
    main()
