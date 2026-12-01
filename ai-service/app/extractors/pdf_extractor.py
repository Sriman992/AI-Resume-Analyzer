
import fitz


def extract_pdf_text(file_bytes: bytes) -> tuple[str, int]:
    """
    Extract text from a PDF file.

    Returns:
        Extracted text and number of pages.
    """
    with fitz.open(stream=file_bytes, filetype="pdf") as document:
        page_text = []

        for page in document:
            page_text.append(page.get_text())

        text = "\n".join(page_text).strip()
        page_count = len(document)

    return text, page_count
