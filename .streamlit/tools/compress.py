"""Logic for compressing a PDF and reporting size savings."""

from io import BytesIO


def format_file_size(size_bytes: int) -> str:
    """Format a file size in bytes as a human-readable string.

    Args:
        size_bytes: The file size in bytes.

    Returns:
        A readable size string such as "256.0 KB" or "1.20 MB".
    """
    if size_bytes < 1024:
        return f"{size_bytes} B"

    size_kb = size_bytes / 1024
    if size_kb < 1024:
        return f"{size_kb:.1f} KB"

    size_mb = size_kb / 1024
    return f"{size_mb:.2f} MB"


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
            "PyMuPDF (required for PDF compression) could not be loaded. "
            "Try reinstalling it with: python -m pip install --upgrade --force-reinstall pymupdf. "
            "On Windows, also make sure the Microsoft Visual C++ Redistributable is installed."
        ) from exc

    return fitz


def compress_pdf(pdf_file) -> tuple[BytesIO, int, int]:
    """Compress a PDF and return the result with size information.

    Args:
        pdf_file: An uploaded PDF file (file-like object).

    Returns:
        A tuple of (compressed_pdf, original_size, compressed_size).

    Raises:
        ValueError: If the file is missing, invalid, or cannot be compressed.
    """
    if pdf_file is None:
        raise ValueError("Please upload a PDF file to compress.")

    file_name = getattr(pdf_file, "name", "uploaded file")

    try:
        pdf_file.seek(0)
        pdf_bytes = pdf_file.read()
    except Exception as exc:
        raise ValueError(f"Could not read '{file_name}'. Please try again.") from exc

    if not pdf_bytes:
        raise ValueError("The uploaded PDF file is empty.")

    original_size = len(pdf_bytes)
    fitz = _load_fitz()

    try:
        document = fitz.open(stream=pdf_bytes, filetype="pdf")
    except Exception as exc:
        raise ValueError(
            f"Could not open '{file_name}'. The file may be corrupt or not a valid PDF."
        ) from exc

    try:
        # Save with cleanup/deflation options to reduce file size.
        compressed_bytes = document.tobytes(
            garbage=4,
            deflate=True,
            clean=True,
        )
    except Exception as exc:
        raise ValueError("Could not compress this PDF.") from exc
    finally:
        document.close()

    compressed_size = len(compressed_bytes)

    # If compression makes the file larger, keep the original bytes.
    if compressed_size >= original_size:
        compressed_bytes = pdf_bytes
        compressed_size = original_size

    output = BytesIO(compressed_bytes)
    output.seek(0)
    return output, original_size, compressed_size
