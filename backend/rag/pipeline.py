def mock_rag_query(question: str, context_type: str) -> str:
    return f"Based on the {context_type} context, here is what I found about: '{question}'. (This is a mock RAG response. In production, this would use ChromaDB and Ollama)."

def ingest_document(title: str, content: str):
    # Mock ingest
    print(f"Mock ingesting document {title} into vector store...")
    pass
