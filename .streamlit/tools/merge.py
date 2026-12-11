"""Logic for merging multiple PDF files into one."""

from io import BytesIO

from pypdf import PdfReader, PdfWriter


def merge_pdfs(pdf_files: list) -> BytesIO:
    """Merge multiple PDF files into a single PDF.

    Args:
        pdf_files: A list of uploaded PDF files (file-like objects).

    Returns:
        A BytesIO buffer containing the merged PDF.

    Raises:
        ValueError: If no files are provided or a file cannot be read.
    """
    if not pdf_files:
        raise ValueError("Please upload at least two PDF files to merge.")

    if len(pdf_files) < 2:
        raise ValueError("Please upload at least two PDF files to merge.")

    writer = PdfWriter()

    for pdf_file in pdf_files:
        # Get a friendly name for error messages.
        file_name = getattr(pdf_file, "name", "uploaded file")

        try:
            # Make sure we read from the beginning of the file.
            pdf_file.seek(0)
            reader = PdfReader(pdf_file)

            # Add every page from the current PDF to the output.
            for page in reader.pages:
                writer.add_page(page)
        except Exception as exc:
            raise ValueError(
                f"Could not read '{file_name}'. The file may be corrupt or not a valid PDF."
            ) from exc

    # Write the merged PDF to an in-memory buffer.
    output = BytesIO()
    writer.write(output)
    writer.close()
    output.seek(0)
    return output
