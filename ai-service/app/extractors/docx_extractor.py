
from io import BytesIO
from docx import Document


def extract_docx_text(file_bytes: bytes) -> str:
    """
    Extract text from paragraphs and tables in a DOCX file.
    """
    document = Document(BytesIO(file_bytes))

    extracted_text = []

    # Extract paragraph text
    for paragraph in document.paragraphs:
        text = paragraph.text.strip()

        if text:
            extracted_text.append(text)

    # Extract table text
    for table in document.tables:
        for row in table.rows:
            row_text = [
                cell.text.strip()
                for cell in row.cells
                if cell.text.strip()
            ]

            if row_text:
                extracted_text.append(" | ".join(row_text))

    return "\n".join(extracted_text).strip()
