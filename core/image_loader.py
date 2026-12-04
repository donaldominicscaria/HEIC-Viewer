from pathlib import Path
from PIL import Image, ExifTags
from pillow_heif import register_heif_opener

register_heif_opener()

SUPPORTED_EXTENSIONS = {
    ".heic", ".heif", ".jpg", ".jpeg", ".png",
    ".webp", ".bmp", ".tif", ".tiff"
}

def list_images(folder):
    path = Path(folder)
    return sorted(
        (p for p in path.iterdir()
         if p.is_file() and p.suffix.lower() in SUPPORTED_EXTENSIONS),
        key=lambda p: p.name.lower()
    )

def open_image(path):
    image = Image.open(path)
    image.load()
    return image

def image_details(path, image):
    size = Path(path).stat().st_size
    exif = image.getexif()
    date = exif.get(36867) or exif.get(306) or "Unknown"
    return (
        f"{Path(path).name}  |  {image.width:,} × {image.height:,}  |  "
        f"{size / 1024:.1f} KB  |  Date: {date}"
    )
