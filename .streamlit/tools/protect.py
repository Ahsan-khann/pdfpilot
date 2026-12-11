"""Logic for adding password protection to a PDF."""

from io import BytesIO

from pypdf import PdfReader, PdfWriter


def protect_pdf(pdf_file, password: str) -> BytesIO:
    """Protect a PDF with a password.

    Args:
        pdf_file: An uploaded PDF file (file-like object).
        password: The password to apply to the PDF.

    Returns:
        A BytesIO buffer containing the protected PDF.

    Raises:
        ValueError: If the file or password is invalid.
    """
    if pdf_file is None:
        raise ValueError("Please upload a PDF file to protect.")

    if not password or not password.strip():
        raise ValueError("Please enter a password to protect the PDF.")

    file_name = getattr(pdf_file, "name", "uploaded file")

    try:
        pdf_file.seek(0)
        reader = PdfReader(pdf_file)
    except Exception as exc:
        raise ValueError(
            f"Could not read '{file_name}'. The file may be corrupt or not a valid PDF."
        ) from exc

    if len(reader.pages) == 0:
        raise ValueError("The uploaded PDF has no pages to protect.")

    writer = PdfWriter()

    try:
        # Copy all pages into a new PDF writer.
        for page in reader.pages:
            writer.add_page(page)

        # Encrypt the new PDF with the provided password.
        writer.encrypt(password)
    except Exception as exc:
        raise ValueError("Could not add a password to this PDF.") from exc

    output = BytesIO()
    writer.write(output)
    writer.close()
    output.seek(0)
    return output
