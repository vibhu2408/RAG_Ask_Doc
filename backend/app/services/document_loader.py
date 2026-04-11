from pathlib import Path
from uuid import uuid4

import httpx
from bs4 import BeautifulSoup
from fastapi import UploadFile
from langchain_community.document_loaders import PyPDFLoader, TextLoader


SUPPORTED_TEXT_SUFFIXES = {".txt", ".md"}


async def save_upload_file(upload: UploadFile, destination_dir: Path) -> Path:
    destination_dir.mkdir(parents=True, exist_ok=True)
    file_id = uuid4().hex
    filename = upload.filename or f"upload-{file_id}"
    destination = destination_dir / f"{file_id}-{filename}"
    content = await upload.read()
    destination.write_bytes(content)
    return destination


def load_document_text(file_path: Path) -> tuple[str, str]:
    suffix = file_path.suffix.lower()

    if suffix == ".pdf":
        pages = PyPDFLoader(str(file_path)).load()
        text = "\n\n".join(page.page_content for page in pages)
        return text, file_path.name

    if suffix in SUPPORTED_TEXT_SUFFIXES:
        docs = TextLoader(str(file_path), encoding="utf-8").load()
        text = "\n\n".join(doc.page_content for doc in docs)
        return text, file_path.name

    raise ValueError(f"Unsupported file type: {suffix}")


async def load_web_page(url: str) -> tuple[str, str]:
    async with httpx.AsyncClient(timeout=20.0, follow_redirects=True) as client:
        response = await client.get(url)
        response.raise_for_status()

    soup = BeautifulSoup(response.text, "html.parser")
    for tag in soup(["script", "style", "noscript"]):
        tag.decompose()

    title = soup.title.string.strip() if soup.title and soup.title.string else url
    text = " ".join(soup.stripped_strings)
    return text, title
