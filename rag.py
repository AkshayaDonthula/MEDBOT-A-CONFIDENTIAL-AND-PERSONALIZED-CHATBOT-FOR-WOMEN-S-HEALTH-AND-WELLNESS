# backend/rag.py

import os
from langchain_community.document_loaders import TextLoader, PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import FAISS
from langchain_ollama import OllamaEmbeddings


VECTORSTORE_PATH = "backend/vectorstore"
DATA_PATH = "backend/data"
INDEX_FILE = "index.faiss"


def load_documents():
    documents = []

    for root, _, files in os.walk(DATA_PATH):
        for file in files:
            file_path = os.path.join(root, file)

            if file.endswith(".txt"):
                loader = TextLoader(
                    file_path,
                    encoding="utf-8"
                )
                documents.extend(loader.load())

            elif file.endswith(".pdf"):
                loader = PyPDFLoader(file_path)
                documents.extend(loader.load())

    return documents


def build_vectorstore(embeddings):
    docs = load_documents()

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=500,
        chunk_overlap=50
    )
    chunks = splitter.split_documents(docs)

    vectorstore = FAISS.from_documents(chunks, embeddings)
    vectorstore.save_local(VECTORSTORE_PATH)
    return vectorstore


def build_or_load_vectorstore():
    embeddings = OllamaEmbeddings(model="nomic-embed-text:latest")

    index_path = os.path.join(VECTORSTORE_PATH, INDEX_FILE)

    # Load existing FAISS index if present
    if os.path.exists(index_path):
        return FAISS.load_local(
            VECTORSTORE_PATH,
            embeddings,
            allow_dangerous_deserialization=True
        )

    # First-time build
    os.makedirs(VECTORSTORE_PATH, exist_ok=True)
    return build_vectorstore(embeddings)


def retrieve_context(query: str, k: int = 3) -> str:
    vectorstore = build_or_load_vectorstore()
    results = vectorstore.similarity_search(query, k=k)

    if not results:
        return ""

    return "\n".join(doc.page_content for doc in results)
