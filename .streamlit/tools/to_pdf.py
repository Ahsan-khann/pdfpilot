"""Logic for converting images into a single PDF."""

from io import BytesIO

import img2pdf
from PIL import Image, UnidentifiedImageError


def images_to_pdf(image_files: list) -> BytesIO:
    """Combine multiple images into a single PDF.

    Args:
        image_files: A list of uploaded image files (file-like objects).

    Returns:
        A BytesIO buffer containing the created PDF.

    Raises:
        ValueError: If no images are provided or an image is invalid.
    """
    if not image_files:
        raise ValueError("Please upload at least one image file.")

    image_bytes_list: list[bytes] = []

    for image_file in image_files:
        file_name = getattr(image_file, "name", "uploaded image")

        try:
            image_file.seek(0)
            image_bytes = image_file.read()
        except Exception as exc:
            raise ValueError(f"Could not read '{file_name}'. Please try again.") from exc

        if not image_bytes:
            raise ValueError(f"'{file_name}' is empty. Please upload a valid image.")

        # Validate the image before passing it to img2pdf.
        try:
            with Image.open(BytesIO(image_bytes)) as image:
                image.verify()
        except (UnidentifiedImageError, OSError) as exc:
            raise ValueError(
                f"'{file_name}' is not a valid image. Please upload JPG or PNG files."
            ) from exc

        image_bytes_list.append(image_bytes)

    try:
        pdf_bytes = img2pdf.convert(image_bytes_list)
    except Exception as exc:
        raise ValueError(
            "Could not convert the uploaded images to a PDF. "
            "Please make sure the files are valid JPG or PNG images."
        ) from exc

    output = BytesIO(pdf_bytes)
    output.seek(0)
    return output
