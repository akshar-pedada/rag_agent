from langchain_chroma import Chroma
from langchain_community.embeddings import HuggingFaceEmbeddings
from app.config import CHROMA_PATH

def get_vectorstore():
    # Free, unlimited, fast
    embeddings = HuggingFaceEmbeddings(
        model_name="sentence-transformers/all-MiniLM-L6-v2"
    )

    vectordb = Chroma(
        collection_name="rag-collection",
        embedding_function=embeddings,
        persist_directory=CHROMA_PATH
    )

    return vectordb
