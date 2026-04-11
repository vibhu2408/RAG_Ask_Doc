from pathlib import Path
from uuid import uuid4

from fastapi import UploadFile

from backend.app.config import get_settings


settings = get_settings()


class LocalDocumentStore:
    def __init__(self) -> None:
        self.upload_dir = Path(settings.upload_dir)
        self.upload_dir.mkdir(parents=True, exist_ok=True)

    def save_upload(self, file: UploadFile) -> tuple[str, str]:
        suffix = Path(file.filename or "").suffix
        safe_name = f"{uuid4().hex}{suffix}"
        output_path = self.upload_dir / safe_name

        with output_path.open("wb") as target:
            target.write(file.file.read())

        return str(output_path), file.filename or safe_name
