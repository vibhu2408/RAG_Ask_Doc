from typing import List, Optional

from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI

from backend.app.config import get_settings
from backend.app.schemas import AskResponse, SourceChunk
from backend.app.services.retrieval import HybridRetrievalService


settings = get_settings()


class RagPipelineService:
    def __init__(self, retrieval_service: HybridRetrievalService) -> None:
        self.retrieval_service = retrieval_service
        self.llm = None
        self.prompt = ChatPromptTemplate.from_template(
            """
You are a careful RAG assistant. Answer the user's question only from the provided context.
If the answer is not supported by the context, say that the answer is not available in the indexed documents.

Question:
{question}

Context:
{context}
"""
        )

    def _get_llm(self):
        if self.llm is None:
            self.llm = ChatOpenAI(
                api_key=settings.openai_api_key,
                model=settings.openai_chat_model,
                temperature=0,
            )
        return self.llm

    def answer(
        self, question: str, document_ids: Optional[List[int]] = None
    ) -> AskResponse:
        retrieved_docs = self.retrieval_service.retrieve(
            question=question,
            document_ids=document_ids,
        )
        context = "\n\n".join(
            [
                f"[{doc.metadata.get('title', 'Untitled')} | chunk {doc.metadata.get('chunk_index')}]\n{doc.page_content}"
                for doc in retrieved_docs
            ]
        )

        chain = self.prompt | self._get_llm()
        result = chain.invoke({"question": question, "context": context})

        sources = [
            SourceChunk(
                document_id=doc.metadata.get("document_id"),
                title=doc.metadata.get("title"),
                chunk_id=doc.metadata.get("chunk_id"),
                score=doc.metadata.get("score"),
                content=doc.page_content,
            )
            for doc in retrieved_docs
        ]

        return AskResponse(answer=result.content, sources=sources)
