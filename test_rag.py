
from tools.rag_tools import (
    build_index,
    search_knowledge_base
)


if __name__ == "__main__":

    print("\n--- Building Knowledge Index ---")

    build_index()

    queries = [
        "FIX orders rejected because of incorrect routing target",
        "Database connection pool timeouts",
        "FIX session heartbeat disconnection",
        "Abnormally slow OMS order processing",
        "Trade booking account mapping failure"
    ]

    for query in queries:

        print("\n" + "=" * 60)

        print("Query:", query)

        result = search_knowledge_base(
            query,
            top_k=2
        )

        for document in result["results"]:

            print(
                document["document_id"],
                "|",
                "Score:",
                document["similarity_score"]
            )

    print("\nRAG retrieval checks completed.")
