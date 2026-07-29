import tempfile, os
from fastapi import APIRouter, UploadFile, File, HTTPException
from pydantic import BaseModel
from app.core.text_extractor import extract_from_pdf, extract_from_image
from app.core.vision import describe_image
from app.core.indexer import add_chunks, stats
from app.core.qa import ask

router = APIRouter(prefix="/api/v1/multimodal", tags=["multimodal"])


@router.post("/upload")
async def upload(file: UploadFile = File(...)):
    suffix = os.path.splitext(file.filename)[1].lower()
    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
        tmp.write(await file.read())
        tmp_path = tmp.name
    try:
        if suffix == ".pdf":
            result = extract_from_pdf(tmp_path)
            for pg in result["pages"]:
                if pg["text"]:
                    add_chunks([pg["text"]], file.filename, pg["page"], "text")
                for img_bytes in pg["images"]:
                    desc = describe_image(img_bytes)
                    add_chunks([desc], file.filename, pg["page"], "image")
            return {"doc": file.filename, "pages": result["total_pages"],
                    "index_stats": stats()}
        else:
            img_bytes = extract_from_image(tmp_path)
            desc = describe_image(img_bytes)
            add_chunks([desc], file.filename, 1, "image")
            return {"doc": file.filename, "description": desc, "index_stats": stats()}
    finally:
        os.unlink(tmp_path)


class AskInput(BaseModel):
    question: str


@router.post("/ask")
def ask_question(body: AskInput):
    return ask(body.question)


@router.get("/stats")
def get_stats():
    return stats()
