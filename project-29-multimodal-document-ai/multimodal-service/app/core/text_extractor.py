"""Extract text and images from PDF/image files."""
import fitz  # PyMuPDF
from pathlib import Path


def extract_from_pdf(path: str) -> dict:
    """Return text pages and image bytes per page."""
    doc = fitz.open(path)
    pages = []
    for i, page in enumerate(doc):
        text = page.get_text().strip()
        images = []
        for img in page.get_images(full=True):
            xref = img[0]
            pix = fitz.Pixmap(doc, xref)
            if pix.n < 5:  # RGB or RGBA
                images.append(pix.tobytes("png"))
        pages.append({"page": i + 1, "text": text, "image_count": len(images),
                      "images": images})
    doc.close()
    return {"total_pages": len(pages), "pages": pages}


def extract_from_image(path: str) -> bytes:
    """Read raw image bytes."""
    return Path(path).read_bytes()
