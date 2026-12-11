"""Logic for splitting a PDF by selecting specific pages."""

from io import BytesIO

from pypdf import PdfReader, PdfWriter


def parse_page_range(page_range: str, total_pages: int) -> list[int]:
    """Parse a page range string into a list of 0-based page indexes.

    Supported formats include "1-3, 5" (1-based, inclusive ranges).

    Args:
        page_range: The page range entered by the user.
        total_pages: The total number of pages in the PDF.

    Returns:
        A list of 0-based page indexes in the order selected by the user.

    Raises:
        ValueError: If the page range is empty or invalid.
    """
    if not page_range or not page_range.strip():
        raise ValueError("Please enter a page range (for example: 1-3, 5).")

    selected_pages: list[int] = []
    parts = page_range.split(",")

    for part in parts:
        token = part.strip()
        if not token:
            raise ValueError("The page range contains an empty value. Please check your input.")

        # Handle a range like "1-3".
        if "-" in token:
            range_parts = token.split("-")
            if len(range_parts) != 2:
                raise ValueError(
                    f"'{token}' is not a valid range. Use a format like 1-3."
                )

            start_text = range_parts[0].strip()
            end_text = range_parts[1].strip()
            if not start_text.isdigit() or not end_text.isdigit():
                raise ValueError(
                    f"'{token}' is not a valid range. Page numbers must be whole numbers."
                )

            start_page = int(start_text)
            end_page = int(end_text)

            if start_page < 1 or end_page < 1:
                raise ValueError("Page numbers must be 1 or greater.")
            if start_page > end_page:
                raise ValueError(
                    f"'{token}' is not a valid range because the start page is greater than the end page."
                )
            if end_page > total_pages:
                raise ValueError(
                    f"Page {end_page} is out of range. This PDF has {total_pages} page(s)."
                )

            for page_number in range(start_page, end_page + 1):
                selected_pages.append(page_number - 1)

        # Handle a single page like "5".
        else:
            if not token.isdigit():
                raise ValueError(
                    f"'{token}' is not a valid page number. Use numbers like 1 or ranges like 1-3."
                )

            page_number = int(token)
            if page_number < 1:
                raise ValueError("Page numbers must be 1 or greater.")
            if page_number > total_pages:
                raise ValueError(
                    f"Page {page_number} is out of range. This PDF has {total_pages} page(s)."
                )

            selected_pages.append(page_number - 1)

    if not selected_pages:
        raise ValueError("Please enter at least one valid page number.")

    return selected_pages


def split_pdf(pdf_file, page_range: str) -> BytesIO:
    """Split a PDF and return a new PDF containing the selected pages.

    Args:
        pdf_file: An uploaded PDF file (file-like object).
        page_range: A page range string such as "1-3, 5".

    Returns:
        A BytesIO buffer containing the split PDF.

    Raises:
        ValueError: If the file or page range is invalid.
    """
    if pdf_file is None:
        raise ValueError("Please upload a PDF file to split.")

    file_name = getattr(pdf_file, "name", "uploaded file")

    try:
        pdf_file.seek(0)
        reader = PdfReader(pdf_file)
    except Exception as exc:
        raise ValueError(
            f"Could not read '{file_name}'. The file may be corrupt or not a valid PDF."
        ) from exc

    total_pages = len(reader.pages)
    if total_pages == 0:
        raise ValueError("The uploaded PDF has no pages to split.")

    page_indexes = parse_page_range(page_range, total_pages)

    writer = PdfWriter()
    try:
        for page_index in page_indexes:
            writer.add_page(reader.pages[page_index])
    except Exception as exc:
        raise ValueError("Could not extract the selected pages from this PDF.") from exc

    output = BytesIO()
    writer.write(output)
    writer.close()
    output.seek(0)
    return output
