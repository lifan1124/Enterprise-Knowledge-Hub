from io import BytesIO
from pathlib import Path
from xml.etree import ElementTree
from zipfile import BadZipFile, ZipFile

from pypdf import PdfReader


def extract_text(filename: str, content: bytes) -> str:
    """Extract readable text from a supported uploaded file."""
    suffix = Path(filename).suffix.lower()

    if suffix == ".txt":
        return _extract_text_file(content)

    if suffix == ".pdf":
        return _extract_pdf(content)

    if suffix == ".docx":
        return _extract_docx(content)

    raise ValueError("Unsupported file type")


def _extract_text_file(content: bytes) -> str:
    for encoding in ("utf-8", "gbk", "utf-16"):
        try:
            text = content.decode(encoding)
            return _require_text(text)
        except UnicodeDecodeError:
            continue

    raise ValueError("The text file encoding is not supported")


def _extract_pdf(content: bytes) -> str:
    try:
        reader = PdfReader(BytesIO(content))
        text = "\n".join(page.extract_text() or "" for page in reader.pages)
    except Exception as exc:
        raise ValueError("Unable to parse the PDF file") from exc

    return _require_text(text)


def _extract_docx(content: bytes) -> str:
    try:
        with ZipFile(BytesIO(content)) as document_file:
            xml_content = document_file.read("word/document.xml")
        root = ElementTree.fromstring(xml_content)
        namespace = {"w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main"}
        paragraphs = []
        for paragraph in root.findall(".//w:p", namespace):
            paragraph_text = "".join(
                node.text or ""
                for node in paragraph.findall(".//w:t", namespace)
            )
            if paragraph_text.strip():
                paragraphs.append(paragraph_text)
        text = "\n".join(paragraphs)
    except (BadZipFile, KeyError, ElementTree.ParseError) as exc:
        raise ValueError("Unable to parse the DOCX file") from exc

    return _require_text(text)


def _require_text(text: str) -> str:
    normalized_text = text.strip()
    if not normalized_text:
        raise ValueError("No readable text was found in the file")

    return normalized_text
