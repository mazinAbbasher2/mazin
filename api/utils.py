import os
from io import BytesIO

from django.core.files.base import ContentFile
from PIL import Image, UnidentifiedImageError

WEBP_QUALITY = 80


def image_to_webp(image_field_file, quality=WEBP_QUALITY):
    """Convert an image file to WebP.

    Returns a ContentFile named '<original-basename>.webp', or None if the
    file is empty, already WebP, or not a readable image.
    """
    name = getattr(image_field_file, "name", None)
    if not name or name.lower().endswith(".webp"):
        return None

    try:
        image_field_file.seek(0)
        img = Image.open(image_field_file)
        img.load()
    except (UnidentifiedImageError, OSError):
        return None

    if img.mode in ("RGBA", "LA") or (img.mode == "P" and "transparency" in img.info):
        img = img.convert("RGBA")
    else:
        img = img.convert("RGB")

    buffer = BytesIO()
    img.save(buffer, format="WEBP", quality=quality, method=6)
    buffer.seek(0)

    base_name = os.path.splitext(os.path.basename(name))[0]
    return ContentFile(buffer.read(), name=f"{base_name}.webp")
