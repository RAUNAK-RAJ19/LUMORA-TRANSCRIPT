import os 
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.documents import Document

CHROMA_DIR = "vector_db"
COLLECTION_NAME = "meeting_transcript"
EMBEDDING_MODEL = "all-MiniLM-L6-v2"

_EMBEDDINGS = None


def get_embeddings():
    global _EMBEDDINGS
    if _EMBEDDINGS is None:
        print("Loading HuggingFace embeddings model (cached globally)...")
        _EMBEDDINGS = HuggingFaceEmbeddings(
            model_name=EMBEDDING_MODEL,
            model_kwargs={"device": "cpu"},
            encode_kwargs={"normalize_embeddings": True}
        )
    return _EMBEDDINGS


def build_vector_store(transcript: str):
    print("Building fast RAG vector store...")

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=600,
        chunk_overlap=100
    )
    chunks = splitter.split_text(transcript)
    if not chunks:
        chunks = [transcript]

    docs = [
        Document(page_content=chunk, metadata={'chunk_index': i})
        for i, chunk in enumerate(chunks)
    ]

    # 1. Primary: Try fast TFIDFRetriever (0.001s, 0MB download, 0 CPU hang)
    try:
        from langchain_community.retrievers import TFIDFRetriever
        retriever = TFIDFRetriever.from_documents(docs, k=8)
        return retriever
    except Exception as e:
        print(f"TFIDFRetriever notice: {e}. Falling back to InMemoryVectorStore...")

    # 2. Secondary: InMemoryVectorStore with HuggingFace embeddings
    try:
        embeddings = get_embeddings()
        from langchain_core.vectorstores import InMemoryVectorStore
        vector_store = InMemoryVectorStore.from_documents(
            documents=docs,
            embedding=embeddings
        )
        return vector_store
    except Exception as e:
        print(f"InMemoryVectorStore notice: {e}. Falling back to Chroma...")
        embeddings = get_embeddings()
        from langchain_community.vectorstores import Chroma
        vector_store = Chroma.from_documents(
            documents=docs,
            embedding=embeddings,
            collection_name=COLLECTION_NAME
        )
        return vector_store


def load_vector_store():
    embeddings = get_embeddings()
    try:
        from langchain_community.vectorstores import Chroma
        return Chroma(
            collection_name=COLLECTION_NAME,
            embedding_function=embeddings,
            persist_directory=CHROMA_DIR
        )
    except Exception as e:
        raise RuntimeError("Failed to load vector store.") from e


def get_retriever(vector_store, k: int = 8):
    if hasattr(vector_store, "as_retriever"):
        return vector_store.as_retriever(
            search_type='similarity',
            search_kwargs={"k": k}
        )
    # Already a retriever instance (e.g. TFIDFRetriever)
    return vector_store




