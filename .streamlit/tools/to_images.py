"""Logic for converting PDF pages to PNG images."""

import zipfile
from io import BytesIO


def _load_fitz():
    """Import PyMuPDF (fitz) with a friendly error if it is unavailable.

    Returns:
        The imported fitz module.

    Raises:
        ValueError: If PyMuPDF cannot be imported.
    """
    try:
        import fitz  # PyMuPDF
    except Exception as exc:
        raise ValueError(
            "PyMuPDF (required for PDF to Images) could not be loaded. "
            "Try reinstalling it with: python -m pip install --upgrade --force-reinstall pymupdf. "
            "On Windows, also make sure the Microsoft Visual C++ Redistributable is installed."
        ) from exc

    return fitz


def pdf_to_images(pdf_file) -> BytesIO:
    """Convert each page of a PDF into a PNG image and return a ZIP file.

    Args:
        pdf_file: An uploaded PDF file (file-like object).

    Returns:
        A BytesIO buffer containing a ZIP of PNG images.

    Raises:
        ValueError: If the file is missing, invalid, or cannot be converted.
    """
    if pdf_file is None:
        raise ValueError("Please upload a PDF file to convert.")

    file_name = getattr(pdf_file, "name", "uploaded file")

    try:
        pdf_file.seek(0)
        pdf_bytes = pdf_file.read()
    except Exception as exc:
        raise ValueError(f"Could not read '{file_name}'. Please try again.") from exc

    if not pdf_bytes:
        raise ValueError("The uploaded PDF file is empty.")

    fitz = _load_fitz()

    try:
        document = fitz.open(stream=pdf_bytes, filetype="pdf")
    except Exception as exc:
        raise ValueError(
            f"Could not open '{file_name}'. The file may be corrupt or not a valid PDF."
        ) from exc

    if document.page_count == 0:
        document.close()
        raise ValueError("The uploaded PDF has no pages to convert.")

    zip_buffer = BytesIO()

    try:
        with zipfile.ZipFile(zip_buffer, mode="w", compression=zipfile.ZIP_DEFLATED) as zip_file:
            # Render each page as a PNG image and add it to the ZIP.
            for page_number in range(document.page_count):
                page = document.load_page(page_number)
                pixmap = page.get_pixmap(dpi=200)
                image_bytes = pixmap.tobytes("png")
                image_name = f"page-{page_number + 1}.png"
                zip_file.writestr(image_name, image_bytes)
    except Exception as exc:
        raise ValueError("Could not convert this PDF to images.") from exc
    finally:
        document.close()

    zip_buffer.seek(0)
    return zip_buffer
