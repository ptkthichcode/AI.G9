"""
file_reader.py - TV1: đọc file đầu vào (.pdf, .docx, .txt, .md) -> văn bản chuẩn hoá.

Hàm chính:  read_document(path) -> dict
{
  "filename": "chuong4.pdf",
  "ext": ".pdf",
  "text": "<toàn bộ văn bản>",
  "pages": [{"page": 1, "text": "..."}, ...],   # PDF: trang thật; còn lại: trang ƯỚC LƯỢNG
  "page_count": 25,
  "pages_estimated": False,                      # True nếu không phải PDF (chia ~WORDS_PER_PAGE từ/trang)
  "word_count": 5400,
}
Lỗi (file không tồn tại, sai định dạng, PDF scan không có chữ) -> raise DocumentReadError với thông báo tiếng Việt.
"""
import re
from pathlib import Path
from typing import Dict, List, Union

SUPPORTED_EXTS = {".pdf", ".docx", ".txt", ".md"}
WORDS_PER_PAGE = 400  # dùng để ước lượng số trang với file không có trang thật


class DocumentReadError(Exception):
    """Không đọc được tài liệu (thông báo thân thiện để hiển thị lên UI)."""


def clean_text(text: str) -> str:
    text = (text or "").replace("\x00", "").replace("\u00a0", " ")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


# ---- Dọn riêng cho PDF slide (PowerPoint -> PDF hay bị vỡ dòng, bullet lỗi, chân trang) ----
_BAD_BULLET_RE = re.compile(r"[\uf000-\uf0ff\ufffd]+\s*")          # bullet Wingdings/Symbol thành ký tự lỗi
_FOOTER_RE = re.compile(r"^\s*\d{1,2}:\d{2}(\s+\d{1,3})?\s*$")   # chân trang kiểu "21:27 2"


def clean_pdf_text(text: str) -> str:
    """Thay bullet lỗi bằng '- ', bỏ chân trang giờ:phút, nối các dòng ngắn bị vỡ (tiêu đề tách từng từ)."""
    text = _BAD_BULLET_RE.sub("- ", text)
    lines = [ln for ln in text.split("\n") if not _FOOTER_RE.match(ln)]
    out, i, n = [], 0, len(lines)
    while i < n:
        cur = lines[i].strip()
        # nối khi: dòng hiện tại ngắn (<=8 từ), cách đúng 1 dòng trống, dòng sau ngắn (<=3 từ)
        while (cur and len(cur.split()) <= 8 and i + 2 < n and lines[i + 1].strip() == ""
               and lines[i + 2].strip() and len(lines[i + 2].split()) <= 3):
            cur += " " + lines[i + 2].strip()
            i += 2
        out.append(cur)
        i += 1
    return clean_text("\n".join(out))


def _split_into_pages(text: str, words_per_page: int = WORDS_PER_PAGE) -> List[Dict]:
    """Chia text thành các 'trang' ước lượng, cắt tại ranh giới dòng."""
    pages, buf, count = [], [], 0
    for line in text.splitlines():
        buf.append(line)
        count += len(line.split())
        if count >= words_per_page:
            pages.append("\n".join(buf).strip())
            buf, count = [], 0
    if buf and "\n".join(buf).strip():
        pages.append("\n".join(buf).strip())
    return [{"page": i, "text": t} for i, t in enumerate(pages, 1)] or [{"page": 1, "text": ""}]


def _read_pdf(path: Path) -> List[Dict]:
    from pypdf import PdfReader
    from pypdf.errors import PdfReadError

    try:
        reader = PdfReader(str(path))
        if reader.is_encrypted:
            try:
                reader.decrypt("")
            except Exception:  # noqa: BLE001
                raise DocumentReadError("PDF bị khoá mật khẩu, vui lòng gỡ khoá rồi tải lại.")
        return [{"page": i, "text": clean_pdf_text(clean_text(p.extract_text() or ""))} for i, p in enumerate(reader.pages, 1)]
    except PdfReadError as e:
        raise DocumentReadError(f"File PDF bị lỗi hoặc không hợp lệ: {e}")


def _read_docx(path: Path) -> str:
    import docx  # python-docx
    from docx.opc.exceptions import PackageNotFoundError

    try:
        d = docx.Document(str(path))
    except PackageNotFoundError:
        raise DocumentReadError("File .docx bị lỗi hoặc không phải định dạng Word hợp lệ.")
    parts = []
    for p in d.paragraphs:
        if not p.text.strip():
            continue
        style = (p.style.name or "").lower() if p.style is not None else ""
        # giữ dấu hiệu tiêu đề để bước Knowledge Map nhận ra cấu trúc chương/mục
        parts.append(f"# {p.text.strip()}" if style.startswith("heading") or style == "title" else p.text.strip())
    for table in d.tables:  # bảng: nối từng hàng bằng " | "
        for row in table.rows:
            cells = [c.text.strip() for c in row.cells if c.text.strip()]
            if cells:
                parts.append(" | ".join(cells))
    return clean_text("\n".join(parts))


def _read_plain(path: Path) -> str:
    raw = path.read_bytes()
    for enc in ("utf-8-sig", "utf-16", "cp1258", "latin-1"):  # cp1258 = tiếng Việt Windows cũ
        try:
            return clean_text(raw.decode(enc))
        except (UnicodeDecodeError, UnicodeError):
            continue
    raise DocumentReadError("Không đoán được bảng mã của file văn bản.")


def read_document(path: Union[str, Path]) -> Dict:
    path = Path(path)
    if not path.is_file():
        raise DocumentReadError(f"Không tìm thấy file: {path.name}")
    ext = path.suffix.lower()
    if ext not in SUPPORTED_EXTS:
        raise DocumentReadError(f"Định dạng {ext or '(không đuôi)'} chưa được hỗ trợ. Hỗ trợ: {', '.join(sorted(SUPPORTED_EXTS))}")

    if ext == ".pdf":
        pages, estimated = _read_pdf(path), False
        text = "\n\n".join(p["text"] for p in pages)
    else:
        text = _read_docx(path) if ext == ".docx" else _read_plain(path)
        pages, estimated = _split_into_pages(text), True

    text = clean_text(text)
    if len(text.split()) < 20:
        raise DocumentReadError(
            "Không trích xuất được nội dung (file quá ngắn hoặc là PDF dạng ảnh scan). "
            "MVP chỉ hỗ trợ tài liệu có văn bản chọn được."
        )
    return {
        "filename": path.name, "ext": ext, "text": text, "pages": pages,
        "page_count": len(pages), "pages_estimated": estimated, "word_count": len(text.split()),
    }