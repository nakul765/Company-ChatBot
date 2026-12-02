
from sentence_transformers import SentenceTransformer


class EmbeddingModel:

    def __init__(self):

        print("Loading embedding model...")

        self.model = SentenceTransformer(
            "sentence-transformers/all-MiniLM-L6-v2",
            device="cpu"
        )

        print("Embedding model loaded successfully!")

    def generate_embeddings(self, texts):

        embeddings = self.model.encode(
            texts,
            convert_to_numpy=True,
            normalize_embeddings=True,
            show_progress_bar=True
        )

        return embeddings

    def generate_single_embedding(self, text):

        embedding = self.model.encode(
            text,
            convert_to_numpy=True,
            normalize_embeddings=True
        )

        return embedding


if __name__ == "__main__":

    embedding_model = EmbeddingModel()

    sample_text = "Find employees working in the HR department."

    vector = embedding_model.generate_single_embedding(
        sample_text
    )

    print("\nGenerated embedding:")
    print(vector)

    print("\nEmbedding dimensions:")
    print(vector.shape)
