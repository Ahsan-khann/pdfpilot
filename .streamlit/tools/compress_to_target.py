"""Logic for compressing a PDF or image to a target file size."""

from io import BytesIO

from PIL import Image, ImageOps, UnidentifiedImageError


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
            "PyMuPDF (required for PDF compression to a target size) could not be loaded. "
            "Try reinstalling it with: python -m pip install --upgrade --force-reinstall pymupdf."
        ) from exc

    return fitz


def _get_file_name(file_obj) -> str:
    """Get a file name from an uploaded file object.

    Args:
        file_obj: An uploaded file-like object.

    Returns:
        The file name, or a default name if unavailable.
    """
    return getattr(file_obj, "name", "uploaded file")


def _get_extension(file_name: str) -> str:
    """Get the lowercase file extension from a file name.

    Args:
        file_name: The file name.

    Returns:
        The extension including the dot, or an empty string.
    """
    if "." not in file_name:
        return ""
    return "." + file_name.rsplit(".", 1)[-1].lower()


def _open_image(file_bytes: bytes, file_name: str) -> Image.Image:
    """Open and normalize an image from bytes.

    Args:
        file_bytes: Raw image bytes.
        file_name: The original file name (for error messages).

    Returns:
        A PIL Image object.

    Raises:
        ValueError: If the image cannot be opened.
    """
    try:
        image = Image.open(BytesIO(file_bytes))
        image = ImageOps.exif_transpose(image)
        image.load()
    except (UnidentifiedImageError, OSError) as exc:
        raise ValueError(
            f"'{file_name}' is not a valid image. Please upload a JPG or PNG file."
        ) from exc
    return image


def _save_image_as_jpeg(image: Image.Image, quality: int) -> bytes:
    """Save a PIL image as JPEG bytes.

    Args:
        image: The image to save.
        quality: JPEG quality (1-95).

    Returns:
        JPEG bytes.
    """
    # JPEG does not support transparency, so place the image on a white background.
    if image.mode in ("RGBA", "LA") or (image.mode == "P" and "transparency" in image.info):
        background = Image.new("RGB", image.size, (255, 255, 255))
        rgba_image = image.convert("RGBA")
        background.paste(rgba_image, mask=rgba_image.split()[-1])
        rgb_image = background
    else:
        rgb_image = image.convert("RGB")

    buffer = BytesIO()
    rgb_image.save(buffer, format="JPEG", quality=quality, optimize=True)
    return buffer.getvalue()


def _compress_image_to_target(file_bytes: bytes, file_name: str, target_bytes: int) -> tuple[BytesIO, int, int, bool, str]:
    """Compress an image to a target size.

    Args:
        file_bytes: Original image bytes.
        file_name: Original file name.
        target_bytes: Target size in bytes.

    Returns:
        A tuple of (output_buffer, original_size, final_size, reached_target, output_name).
    """
    original_size = len(file_bytes)
    image = _open_image(file_bytes, file_name)

    best_bytes = file_bytes
    reached_target = original_size <= target_bytes

    # Try reducing JPEG quality first.
    quality_steps = [85, 75, 65, 55, 45, 35, 25, 15, 10]
    for quality in quality_steps:
        candidate = _save_image_as_jpeg(image, quality)
        if len(candidate) < len(best_bytes):
            best_bytes = candidate
        if len(candidate) <= target_bytes:
            best_bytes = candidate
            reached_target = True
            break

    # If quality reduction is not enough, also reduce dimensions.
    if not reached_target:
        scale_steps = [0.9, 0.8, 0.7, 0.6, 0.5, 0.4, 0.3]
        for scale in scale_steps:
            new_width = max(1, int(image.width * scale))
            new_height = max(1, int(image.height * scale))
            resized = image.resize((new_width, new_height), Image.LANCZOS)

            for quality in [75, 60, 45, 30, 20, 10]:
                candidate = _save_image_as_jpeg(resized, quality)
                if len(candidate) < len(best_bytes):
                    best_bytes = candidate
                if len(candidate) <= target_bytes:
                    best_bytes = candidate
                    reached_target = True
                    break

            if reached_target:
                break

    # Use a .jpg name because the compressed output is saved as JPEG.
    base_name = file_name.rsplit(".", 1)[0] if "." in file_name else file_name
    output_name = f"{base_name}_compressed.jpg"

    output = BytesIO(best_bytes)
    output.seek(0)
    return output, original_size, len(best_bytes), reached_target, output_name


def _compress_pdf_to_target(file_bytes: bytes, file_name: str, target_bytes: int) -> tuple[BytesIO, int, int, bool, str]:
    """Compress a PDF to a target size by rendering pages as compressed images.

    Args:
        file_bytes: Original PDF bytes.
        file_name: Original file name.
        target_bytes: Target size in bytes.

    Returns:
        A tuple of (output_buffer, original_size, final_size, reached_target, output_name).

    Raises:
        ValueError: If the PDF cannot be processed.
    """
    fitz = _load_fitz()
    original_size = len(file_bytes)

    try:
        document = fitz.open(stream=file_bytes, filetype="pdf")
    except Exception as exc:
        raise ValueError(
            f"Could not open '{file_name}'. The file may be corrupt or not a valid PDF."
        ) from exc

    if document.page_count == 0:
        document.close()
        raise ValueError("The uploaded PDF has no pages to compress.")

    best_bytes = file_bytes
    reached_target = original_size <= target_bytes

    # Try progressively smaller scale/quality combinations.
    attempts = [
        (1.0, 75),
        (1.0, 60),
        (0.9, 60),
        (0.8, 55),
        (0.7, 50),
        (0.6, 45),
        (0.5, 40),
        (0.4, 35),
        (0.3, 25),
    ]

    try:
        for scale, quality in attempts:
            new_doc = fitz.open()
            try:
                for page_index in range(document.page_count):
                    page = document.load_page(page_index)
                    pixmap = page.get_pixmap(matrix=fitz.Matrix(scale, scale), alpha=False)
                    jpg_bytes = pixmap.tobytes("jpeg", jpg_quality=quality)

                    # Create a new page with the same visible size as the original page.
                    rect = page.rect
                    new_page = new_doc.new_page(width=rect.width, height=rect.height)
                    new_page.insert_image(rect, stream=jpg_bytes)

                candidate = new_doc.tobytes(deflate=True, garbage=4)
            finally:
                new_doc.close()

            if len(candidate) < len(best_bytes):
                best_bytes = candidate
            if len(candidate) <= target_bytes:
                best_bytes = candidate
                reached_target = True
                break
    except Exception as exc:
        document.close()
        raise ValueError("Could not compress this PDF to the target size.") from exc
    finally:
        document.close()

    base_name = file_name.rsplit(".", 1)[0] if "." in file_name else file_name
    output_name = f"{base_name}_compressed.pdf"

    output = BytesIO(best_bytes)
    output.seek(0)
    return output, original_size, len(best_bytes), reached_target, output_name


def compress_to_target(file_obj, target_kb: int) -> tuple[BytesIO, int, int, bool, str]:
    """Compress a PDF or image toward a target size in KB.

    Args:
        file_obj: An uploaded PDF or image file (file-like object).
        target_kb: The desired maximum file size in kilobytes.

    Returns:
        A tuple of (output_buffer, original_size, final_size, reached_target, output_name).

    Raises:
        ValueError: If the input is invalid or the file cannot be processed.
    """
    if file_obj is None:
        raise ValueError("Please upload a PDF or image file.")

    if target_kb is None or int(target_kb) < 1:
        raise ValueError("Please enter a target size of at least 1 KB.")

    target_kb = int(target_kb)
    target_bytes = target_kb * 1024
    file_name = _get_file_name(file_obj)
    extension = _get_extension(file_name)

    try:
        file_obj.seek(0)
        file_bytes = file_obj.read()
    except Exception as exc:
        raise ValueError(f"Could not read '{file_name}'. Please try again.") from exc

    if not file_bytes:
        raise ValueError("The uploaded file is empty.")

    if extension == ".pdf":
        return _compress_pdf_to_target(file_bytes, file_name, target_bytes)

    if extension in {".jpg", ".jpeg", ".png"}:
        return _compress_image_to_target(file_bytes, file_name, target_bytes)

    raise ValueError("Unsupported file type. Please upload a PDF, JPG, or PNG file.")
