"""Document parsing endpoints that do not require MongoDB."""

from pathlib import Path
import tempfile

from fastapi import APIRouter, File, HTTPException, UploadFile
from pydantic import BaseModel

from core.pipeline import parse_document, parse_text

router = APIRouter(prefix="/api/v1/parse", tags=["Document"])


class ParseTextRequest(BaseModel):
    title: str = "Tài liệu nhập trực tiếp"
    text: str


@router.post("/text")
def parse_text_endpoint(request: ParseTextRequest):
    return parse_text(request.title, request.text)


@router.post("/document")
async def parse_document_endpoint(file: UploadFile = File(...)):
    suffix = Path(file.filename or "").suffix
    try:
        contents = await file.read()
        if not contents:
            raise HTTPException(status_code=400, detail="Tệp tài liệu đang trống.")
        with tempfile.NamedTemporaryFile(suffix=suffix) as temporary_file:
            temporary_file.write(contents)
            temporary_file.flush()
            return parse_document(temporary_file.name)
    finally:
        await file.close()
