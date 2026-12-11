"""Logic for combining front and back ID card images into one A4 PDF."""

from io import BytesIO

from PIL import Image, ImageOps, UnidentifiedImageError


# A4 size at 300 DPI (portrait): 8.27 x 11.69 inches.
A4_WIDTH_PX = 2480
A4_HEIGHT_PX = 3508
PAGE_MARGIN_PX = 150
GAP_PX = 120


def _open_image(file_obj, label: str) -> Image.Image:
    """Open and validate an uploaded image file.

    Args:
        file_obj: An uploaded image file (file-like object).
        label: A label used in error messages (for example, "front image").

    Returns:
        A PIL Image object in RGB/RGBA-compatible form.

    Raises:
        ValueError: If the file is missing or not a valid image.
    """
    if file_obj is None:
        raise ValueError(f"Please upload the {label}.")

    file_name = getattr(file_obj, "name", label)

    try:
        file_obj.seek(0)
        image = Image.open(file_obj)
        image = ImageOps.exif_transpose(image)
        image.load()
    except (UnidentifiedImageError, OSError) as exc:
        raise ValueError(
            f"'{file_name}' is not a valid image. Please upload a JPG or PNG file."
        ) from exc

    return image


def _prepare_image(image: Image.Image) -> Image.Image:
    """Convert an image to RGB for PDF placement.

    Args:
        image: The source image.

    Returns:
        An RGB image with transparency flattened onto white.
    """
    if image.mode in ("RGBA", "LA") or (image.mode == "P" and "transparency" in image.info):
        rgba_image = image.convert("RGBA")
        background = Image.new("RGB", rgba_image.size, (255, 255, 255))
        background.paste(rgba_image, mask=rgba_image.split()[-1])
        return background

    return image.convert("RGB")


def _fit_image(image: Image.Image, max_width: int, max_height: int) -> Image.Image:
    """Resize an image to fit within a box while keeping aspect ratio.

    Args:
        image: The image to resize.
        max_width: Maximum allowed width in pixels.
        max_height: Maximum allowed height in pixels.

    Returns:
        A resized image.
    """
    resized = image.copy()
    resized.thumbnail((max_width, max_height), Image.LANCZOS)
    return resized


def merge_cnic_images(front_image_file, back_image_file) -> BytesIO:
    """Create a single-page A4 PDF with front and back ID card images.

    The images are placed vertically (front on top, back below) with margins.

    Args:
        front_image_file: Uploaded front image file.
        back_image_file: Uploaded back image file.

    Returns:
        A BytesIO buffer containing the generated PDF.

    Raises:
        ValueError: If inputs are invalid or the PDF cannot be created.
    """
    front_image = _prepare_image(_open_image(front_image_file, "front image"))
    back_image = _prepare_image(_open_image(back_image_file, "back image"))

    # Create a white A4 canvas.
    canvas = Image.new("RGB", (A4_WIDTH_PX, A4_HEIGHT_PX), (255, 255, 255))

    available_width = A4_WIDTH_PX - (PAGE_MARGIN_PX * 2)
    available_height = A4_HEIGHT_PX - (PAGE_MARGIN_PX * 2) - GAP_PX
    slot_height = available_height // 2

    front_resized = _fit_image(front_image, available_width, slot_height)
    back_resized = _fit_image(back_image, available_width, slot_height)

    # Center each image within its slot.
    front_x = (A4_WIDTH_PX - front_resized.width) // 2
    front_y = PAGE_MARGIN_PX + ((slot_height - front_resized.height) // 2)

    back_slot_top = PAGE_MARGIN_PX + slot_height + GAP_PX
    back_x = (A4_WIDTH_PX - back_resized.width) // 2
    back_y = back_slot_top + ((slot_height - back_resized.height) // 2)

    canvas.paste(front_resized, (front_x, front_y))
    canvas.paste(back_resized, (back_x, back_y))

    output = BytesIO()
    try:
        canvas.save(output, format="PDF", resolution=300.0)
    except Exception as exc:
        raise ValueError("Could not create the PDF. Please try again.") from exc

    output.seek(0)
    return output
