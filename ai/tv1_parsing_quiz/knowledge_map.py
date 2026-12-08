# File: ai/tv1_parsing_quiz/knowledge_map.py
import json
from typing import Optional
from ai.llm_client import call_llm_json, provider_for
from core.constants import VIETNAMESE_CASE_RULE
from core.text import compact_text_for_llm

def generate_knowledge_map(cleaned_text: str, total_pages: int, provider: Optional[str] = None) -> dict:
    """
    Trích xuất Knowledge Map từ văn bản đã làm sạch, trả về cấu trúc JSON chuẩn.
    """
    # System Prompt chứa Schema JSON yêu cầu của báo cáo
    system_prompt = f"""
    Bạn là hệ thống Document Parsing. Nhiệm vụ: Đọc văn bản từ slide dài {total_pages} trang và bóc tách thành Bản đồ cấu trúc.
    
    QUY TẮC TÍNH THỜI GIAN (minutes) THEO ĐỘ KHÓ:
    - EASY (Khái niệm cơ bản, giới thiệu): 1.5 phút/trang.
    - MEDIUM (Định nghĩa chuyên sâu, sơ đồ khối): 3 phút/trang.
    - HARD (Công thức cốt lõi, truy vấn SQL, chuẩn hóa CSDL): 5 phút/trang.
    Làm tròn phút lên số nguyên gần nhất.
    {VIETNAMESE_CASE_RULE}
    
    BẠN PHẢI TRẢ VỀ ĐỊNH DẠNG JSON CHÍNH XÁC NHƯ SAU:
    {{
      "document_title": "Tên tài liệu",
      "sections": [
        {{
          "id": "SEC_01",
          "title": "Tên chương/mục",
          "pages": "1-15",
          "difficulty": "EASY",
          "minutes": 23,
          "passed": false,
          "key_points": ["Ý chính 1", "Ý chính 2", "Ý chính 3"]
        }}
      ]
    }}
    """

    try:
        # Gọi API với JSON mode, bạn có thể đổi provider="openai" nếu muốn test chéo
        raw_json = call_llm_json(
            prompt=compact_text_for_llm(cleaned_text),
            system_prompt=system_prompt,
            provider=provider if provider is not None else provider_for("ai1"),
            max_tokens=4000,
        )

        # Load JSON string thành Python Dictionary
        knowledge_map = json.loads(raw_json)
        return knowledge_map

    except json.JSONDecodeError as e:
        print(f"Lỗi khi ép kiểu JSON (độ dài nội dung: {len(raw_json) if 'raw_json' in locals() else 0} ký tự).")
        # Trả về fallback schema để không làm sập luồng của TV3
        return {"document_title": "Lỗi phân tích", "sections": []}
    except Exception as e:
        print(f"Lỗi gọi LLM API ({type(e).__name__}).")
        return {"document_title": "Lỗi hệ thống", "sections": []}

# --- Block code dùng để test nhanh file này độc lập ---
if __name__ == "__main__":
    # Giả định bạn đã import hàm đọc text từ file_reader.py
    # from ai.tv1_parsing_quiz.file_reader import clean_pdf_text

    sample_text = "Nội dung slide C3_2.pdf ở đây..."
    pages_count = 111

    print("Đang gọi LLM (Gemini)...")
    result = generate_knowledge_map(sample_text, pages_count, provider="gemini")
    print(json.dumps(result, indent=2, ensure_ascii=False))