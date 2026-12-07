
from retrieval.embedding_model import EmbeddingModel
from database.vector_db import VectorDatabase


class RAGRetriever:

    def __init__(self):

        self.embedding_model = EmbeddingModel()
        self.vector_db = VectorDatabase()

        self.valid_roles = [
            "admin",
            "hr",
            "manager",
            "employee"
        ]

    # ======================================
    # VALIDATE USER ROLE
    # ======================================

    def validate_role(self, user_role):

        role = (
            user_role.strip().lower()
            if isinstance(user_role, str)
            else None
        )

        if role not in self.valid_roles:

            raise PermissionError(
                "Invalid or unauthorized user role."
            )

        return role

    # ======================================
    # GENERATE QUERY EMBEDDING
    # ======================================

    def generate_query_embedding(self, query):

        if not isinstance(query, str) or not query.strip():

            raise ValueError(
                "Search query cannot be empty."
            )

        return self.embedding_model.generate_embeddings(
            [query]
        )[0]

    # ======================================
    # EMPLOYEE DOCUMENT RETRIEVAL
    # ======================================

    def retrieve(
        self,
        query,
        top_k=5,
        where=None,
        user_role=None
    ):

        role = self.validate_role(user_role)

        # Employee records are restricted to Admin and HR.
        if role not in ["admin", "hr"]:

            raise PermissionError(
                "Your role is not authorized to retrieve employee records."
            )

        query_embedding = self.generate_query_embedding(query)

        return self.vector_db.search(
            query_embedding=query_embedding,
            n_results=top_k,
            where=where,
            collection_name="employee"
        )

    # ======================================
    # EMPLOYEE CONTEXT
    # ======================================

    def retrieve_context(
        self,
        query,
        top_k=5,
        where=None,
        user_role=None
    ):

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

    # ======================================
    # COMPANY DOCUMENT RETRIEVAL
    # ======================================

    def retrieve_company(
        self,
        query,
        top_k=5,
        user_role=None
    ):

        role = self.validate_role(user_role)

        query_embedding = self.generate_query_embedding(query)

        return self.vector_db.search(
            query_embedding=query_embedding,
            n_results=top_k,
            collection_name="company"
        )

    # ======================================
    # COMPANY CONTEXT
    # ======================================

    def retrieve_company_context(
        self,
        query,
        top_k=5,
        user_role=None
    ):

        results = self.retrieve_company(
            query=query,
            top_k=top_k,
            user_role=user_role
        )

        documents = results.get("documents", [[]])[0]

        if not documents:

            return "No relevant company information found."

        return "\n\n".join(documents)


# ==========================================
# TEST
# ==========================================

if __name__ == "__main__":

    retriever = RAGRetriever()

    print("\n" + "=" * 50)
    print("EMPLOYEE RAG RETRIEVAL TEST")
    print("=" * 50)

    try:

        context = retriever.retrieve_context(
            query="Find employees from the HR department",
            top_k=3,
            user_role="hr"
        )

        print(context)

    except PermissionError as error:

        print("Access denied:", error)

    print("\n" + "=" * 50)
    print("COMPANY RAG RETRIEVAL TEST")
    print("=" * 50)

    try:

        context = retriever.retrieve_company_context(
            query="What services does Reflex Software provide?",
            top_k=5,
            user_role="employee"
        )

        print(context)

    except PermissionError as error:

        print("Access denied:", error)
