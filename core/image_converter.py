from pathlib import Path
from PIL import Image

def convert_image(source, destination, output_format):
    source = Path(source)
    destination = Path(destination)
    fmt = output_format.upper()

    with Image.open(source) as image:
        if fmt in {"JPG", "JPEG"}:
            if image.mode in ("RGBA", "LA") or "transparency" in image.info:
                background = Image.new("RGB", image.size, "white")
                if image.mode == "RGBA":
                    background.paste(image, mask=image.getchannel("A"))
                else:
                    background.paste(image.convert("RGBA"),
                                     mask=image.convert("RGBA").getchannel("A"))
                image = background
            else:
                image = image.convert("RGB")
            image.save(destination, "JPEG", quality=95, optimize=True)
        elif fmt == "PNG":
            image.save(destination, "PNG", optimize=True)
        else:
            raise ValueError(f"Unsupported output format: {fmt}")
