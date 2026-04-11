import chromadb
from langchain_chroma import Chroma
from langchain_openai import OpenAIEmbeddings

from backend.app.config import get_settings


settings = get_settings()


class VectorStoreService:
    def __init__(self) -> None:
        self.persist_dir = settings.chroma_persist_dir
        self.collection_name = "ask_my_doc_chunks"
        self.client = chromadb.PersistentClient(path=self.persist_dir)
        self._embeddings = None
        self._vector_store = None

    def _get_embeddings(self):
        if self._embeddings is None:
            self._embeddings = OpenAIEmbeddings(
                api_key=settings.openai_api_key,
                model=settings.openai_embedding_model,
            )
        return self._embeddings

    def _get_vector_store(self):
        if self._vector_store is None:
            self._vector_store = Chroma(
                collection_name=self.collection_name,
                persist_directory=self.persist_dir,
                embedding_function=self._get_embeddings(),
            )
        return self._vector_store

    def add_documents(self, documents):
        ids = [doc.metadata["chunk_id"] for doc in documents]
        self._get_vector_store().add_documents(documents=documents, ids=ids)

    def similarity_search(self, question: str, k: int):
        return self._get_vector_store().similarity_search(question, k=k)

    def get_all_chunks(self):
        collection = self.client.get_or_create_collection(name=self.collection_name)
        return collection.get(include=["documents", "metadatas"])
