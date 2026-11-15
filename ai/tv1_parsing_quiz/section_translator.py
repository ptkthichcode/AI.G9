"""Translate document sections to Vietnamese without mutating source content."""

import json

from ai.llm_client import call_llm_json, provider_for
from core.constants import VIETNAMESE_CASE_RULE


MAX_CHUNK_LENGTH = 3000


def _split_paragraphs(text, max_length=MAX_CHUNK_LENGTH):
    chunks = []
    current = []
    current_length = 0
    for paragraph in str(text or "").splitlines(keepends=True):
        if current and current_length + len(paragraph) > max_length:
            chunks.append("".join(current))
            current = []
            current_length = 0
        if len(paragraph) > max_length:
            for index in range(0, len(paragraph), max_length):
                part = paragraph[index:index + max_length]
                if current:
                    chunks.append("".join(current))
                    current = []
                    current_length = 0
                chunks.append(part)
        else:
            current.append(paragraph)
            current_length += len(paragraph)
    if current:
        chunks.append("".join(current))
    return chunks or [""]


def translate_text(text, provider=None):
    """Translate all chunks, returning no partial result if any chunk fails."""
    source = str(text or "")
    if not source.strip():
        return {"error": "Nội dung cần dịch đang trống."}
    provider = provider if provider is not None else provider_for("ai1")
    if not provider:
        return {"error": "Chưa cấu hình dịch vụ AI."}
    translations = []
    system_prompt = (
        "Dịch đoạn tài liệu sau sang tiếng Việt tự nhiên, chính xác. "
        "Giữ nguyên số liệu, công thức, ký hiệu, tên riêng và đoạn code; "
        "thuật ngữ chuyên ngành dịch sang tiếng Việt và ghi thuật ngữ gốc trong ngoặc "
        "ở lần xuất hiện đầu tiên của mỗi đoạn. Giữ nguyên xuống dòng và thứ tự đoạn; "
        "không tóm tắt, không thêm bớt ý. Chỉ trả JSON hợp lệ dạng "
        '{"translation":"..."}.\n'
        f"{VIETNAMESE_CASE_RULE}"
    )
    for chunk in _split_paragraphs(source):
        try:
            raw = call_llm_json(
                prompt=chunk,
                system_prompt=system_prompt,
                provider=provider,
                max_tokens=4000,
            )
            data = json.loads(raw)
            translation = data.get("translation") if isinstance(data, dict) else None
            if not isinstance(translation, str):
                return {"error": "Dịch vụ AI trả về bản dịch không hợp lệ."}
            translations.append(translation)
        except (ValueError, TypeError, KeyError, json.JSONDecodeError) as error:
            return {"error": f"Không thể dịch tài liệu: {error}"}
        except Exception as error:
            return {"error": f"Không thể dịch tài liệu: {error}"}
    return {"translation": "".join(translations)}
