"""Uploaded images are decoded and written out again.

Only pixels survive: scripts hidden in files, odd formats and photo metadata such
as GPS position are all dropped.
"""
import io
import re
import uuid
import warnings

from PIL import Image, ImageOps

from .models import Media

ALLOWED = {"PNG", "JPEG", "WEBP", "GIF"}
MAX_BYTES = 8 * 1024 * 1024
MAX_PIXELS = 24_000_000
MAX_SIDE = 2000


def read_pdf(file) -> Media:
    """A PDF is kept as it is, so it is only ever served as a download (see routes/public.py)."""
    raw = file.read(MAX_BYTES + 1)
    if len(raw) > MAX_BYTES:
        raise ValueError("Use a PDF smaller than 8 MB.")
    if not raw.startswith(b"%PDF-") or b"%%EOF" not in raw[-2048:]:
        raise ValueError("That file isn't a complete PDF.")
    return Media(id=uuid.uuid4().hex, filename=clean_name(file.filename, "resume.pdf"), mime="application/pdf", width=0, height=0, size=len(raw), data=raw)


def clean_name(name, fallback):
    return re.sub(r"[^\w. -]", "_", (name or fallback).replace("\\", "/").split("/")[-1])[-120:] or fallback


def read_upload(file) -> Media:
    raw = file.read(MAX_BYTES + 1)
    if len(raw) > MAX_BYTES:
        raise ValueError("Use an image smaller than 8 MB.")
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("error")
            im = Image.open(io.BytesIO(raw), formats=sorted(ALLOWED))
            if im.width * im.height > MAX_PIXELS:
                raise ValueError("That image is too large. Use one under 24 megapixels.")
            fmt = im.format
            im.load()
    except ValueError as e:
        if "too large" in str(e):
            raise
        raise ValueError("That file isn't a PNG, JPEG, WebP or GIF image.") from None
    except Exception:
        raise ValueError("That file isn't a PNG, JPEG, WebP or GIF image.") from None
    im = ImageOps.exif_transpose(im)
    if max(im.size) > MAX_SIDE:
        im.thumbnail((MAX_SIDE, MAX_SIDE), Image.Resampling.LANCZOS)
    out = io.BytesIO()
    if fmt == "JPEG":
        im.convert("RGB").save(out, "JPEG", quality=86, progressive=True)
        mime = "image/jpeg"
    elif fmt == "WEBP":
        im.convert("RGBA").save(out, "WEBP", quality=88)
        mime = "image/webp"
    else:
        im.convert("RGBA").save(out, "PNG")
        mime = "image/png"
    data = out.getvalue()
    return Media(id=uuid.uuid4().hex, filename=clean_name(file.filename, "image"), mime=mime, width=im.width, height=im.height, size=len(data), data=data)
