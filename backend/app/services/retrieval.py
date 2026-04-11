from collections import defaultdict
from typing import List, Optional

from langchain_community.retrievers import BM25Retriever
from langchain_core.documents import Document

from backend.app.config import get_settings
from backend.app.services.vector_store import VectorStoreService


settings = get_settings()


class HybridRetrievalService:
    def __init__(self, vector_store_service: VectorStoreService) -> None:
        self.vector_store_service = vector_store_service

    def retrieve(
        self, question: str, document_ids: Optional[List[int]] = None
    ) -> List[Document]:
        semantic_docs = self.vector_store_service.similarity_search(
            question, k=settings.top_k_semantic
        )
        if document_ids:
            semantic_docs = [
                doc
                for doc in semantic_docs
                if int(doc.metadata.get("document_id")) in document_ids
            ]
        corpus_docs = self._build_bm25_corpus(document_ids=document_ids)
        bm25_docs = self._bm25_search(question, corpus_docs)
        fused_docs = self._reciprocal_rank_fusion(semantic_docs, bm25_docs)
        return fused_docs[: settings.top_k_context]

    def _build_bm25_corpus(
        self, document_ids: Optional[List[int]] = None
    ) -> List[Document]:
        payload = self.vector_store_service.get_all_chunks()
        docs: List[Document] = []

        documents = payload.get("documents", [])
        metadatas = payload.get("metadatas", [])

        for content, metadata in zip(documents, metadatas):
            current_document_id = int(metadata.get("document_id"))
            if document_ids and current_document_id not in document_ids:
                continue
            docs.append(Document(page_content=content, metadata=metadata))

        return docs

    def _bm25_search(self, question: str, corpus_docs: List[Document]) -> List[Document]:
        if not corpus_docs:
            return []
        retriever = BM25Retriever.from_documents(corpus_docs)
        retriever.k = settings.top_k_bm25
        return retriever.invoke(question)

    def _reciprocal_rank_fusion(
        self, semantic_docs: List[Document], bm25_docs: List[Document], k: int = 60
    ) -> List[Document]:
        scores: dict[str, float] = defaultdict(float)
        doc_map: dict[str, Document] = {}

        for rank, doc in enumerate(semantic_docs, start=1):
            chunk_id = doc.metadata["chunk_id"]
            scores[chunk_id] += 1 / (k + rank)
            doc_map[chunk_id] = doc

        for rank, doc in enumerate(bm25_docs, start=1):
            chunk_id = doc.metadata["chunk_id"]
            scores[chunk_id] += 1 / (k + rank)
            doc_map[chunk_id] = doc

        ranked = sorted(scores.items(), key=lambda item: item[1], reverse=True)
        fused_docs: List[Document] = []
        for chunk_id, score in ranked:
            doc = doc_map[chunk_id]
            doc.metadata["score"] = round(score, 5)
            fused_docs.append(doc)
        return fused_docs
