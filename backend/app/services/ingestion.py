from pathlib import Path

import requests
from bs4 import BeautifulSoup
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_core.documents import Document
from pypdf import PdfReader


class IngestionService:
    def __init__(self) -> None:
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=900,
            chunk_overlap=180,
        )

    def load_from_file(self, file_path: str, title: str, document_id: int) -> list[Document]:
        suffix = Path(file_path).suffix.lower()
        if suffix == ".pdf":
            text = self._read_pdf(file_path)
        elif suffix in {".txt", ".md"}:
            text = Path(file_path).read_text(encoding="utf-8", errors="ignore")
        else:
            raise ValueError(f"Unsupported file type: {suffix}")

        return self._to_chunks(text=text, title=title, source=file_path, document_id=document_id)

    def load_from_url(self, url: str, title: str, document_id: int) -> list[Document]:
        response = requests.get(url, timeout=20)
        response.raise_for_status()

        soup = BeautifulSoup(response.text, "html.parser")
        for tag in soup(["script", "style", "noscript"]):
            tag.extract()

        page_title = title or (soup.title.text.strip() if soup.title else url)
        text = " ".join(soup.stripped_strings)
        return self._to_chunks(text=text, title=page_title, source=url, document_id=document_id)

    def _read_pdf(self, file_path: str) -> str:
        reader = PdfReader(file_path)
        pages = [page.extract_text() or "" for page in reader.pages]
        return "\n".join(pages)

    def _to_chunks(
        self, text: str, title: str, source: str, document_id: int
    ) -> list[Document]:
        raw_chunks = self.text_splitter.split_text(text)
        documents: list[Document] = []

        for index, chunk in enumerate(raw_chunks):
            documents.append(
                Document(
                    page_content=chunk,
                    metadata={
                        "document_id": document_id,
                        "title": title,
                        "source": source,
                        "chunk_index": index,
                        "chunk_id": f"{document_id}:{index}",
                    },
                )
            )

        return documents
