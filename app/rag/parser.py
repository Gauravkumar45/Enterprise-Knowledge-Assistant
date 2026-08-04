from io import BytesIO, StringIO
from pathlib import Path

import pandas as pd
from docx import Document as DocxDocument
from pptx import Presentation
from pypdf import PdfReader


class UnsupportedDocumentType(ValueError):
    pass


class DocumentParser:
    def parse(self, filename: str, content: bytes) -> str:
        suffix = Path(filename).suffix.lower()

        if suffix == ".pdf":
            return self._parse_pdf(content)
        if suffix == ".docx":
            return self._parse_docx(content)
        if suffix == ".pptx":
            return self._parse_pptx(content)
        if suffix == ".csv":
            return self._parse_csv(content)

        raise UnsupportedDocumentType(
            "Only PDF, DOCX, PPTX, and CSV uploads are supported."
        )

    def _parse_pdf(self, content: bytes) -> str:
        reader = PdfReader(BytesIO(content))
        return "\n\n".join(page.extract_text() or "" for page in reader.pages)

    def _parse_docx(self, content: bytes) -> str:
        document = DocxDocument(BytesIO(content))
        return "\n".join(paragraph.text for paragraph in document.paragraphs)

    def _parse_pptx(self, content: bytes) -> str:
        presentation = Presentation(BytesIO(content))
        texts: list[str] = []
        for slide in presentation.slides:
            for shape in slide.shapes:
                if hasattr(shape, "text"):
                    texts.append(shape.text)
        return "\n".join(texts)

    def _parse_csv(self, content: bytes) -> str:
        text = content.decode("utf-8", errors="replace")
        dataframe = pd.read_csv(StringIO(text))
        return dataframe.to_csv(index=False)
