import json
from typing import Optional
from ai.llm_client import call_llm_json, provider_for
from core.constants import VIETNAMESE_CASE_RULE
from core.text import compact_text_for_llm

def generate_diagnostic_quiz(
    cleaned_text: str,
    knowledge_map: dict,
    num_questions: int = 5,
    provider: Optional[str] = None,
) -> dict:
    """
    Sinh Quiz chẩn đoán từ tài liệu và map mỗi câu hỏi vào ID của Knowledge Map
    để khấu trừ tiến độ học tập.
    """
    # Trích xuất danh sách các section ID và Title để LLM biết cần hỏi vào đâu
    sections_info = "\n".join([f"- ID: {sec['id']}, Tiêu đề: {sec['title']}" for sec in knowledge_map.get("sections", [])])

    system_prompt = f"""
    Bạn là một chuyên gia giáo dục. Dựa vào nội dung tài liệu và Danh sách các mục dưới đây, hãy sinh ra {num_questions} câu hỏi trắc nghiệm để đánh giá xem học viên đã nắm vững phần nào.
    
    Danh sách các mục trong tài liệu:
    {sections_info}
    
    YÊU CẦU:
    {VIETNAMESE_CASE_RULE}
    1. Trải đều câu hỏi ra các mục khác nhau.
    2. Mỗi câu hỏi phải có 4 đáp án (A, B, C, D) và chỉ 1 đáp án đúng.
    3. Gắn chính xác 'section_id' cho mỗi câu hỏi dựa vào Danh sách các mục ở trên, để hệ thống biết câu hỏi này dùng để kiểm tra kiến thức của mục nào.
    
    BẠN PHẢI TRẢ VỀ ĐỊNH DẠNG JSON CHÍNH XÁC NHƯ SAU:
    {{
      "quiz": [
        {{
          "question": "Nội dung câu hỏi...",
          "options": {{
            "A": "Đáp án A",
            "B": "Đáp án B",
            "C": "Đáp án C",
            "D": "Đáp án D"
          }},
          "correct_answer": "A",
          "section_id": "SEC_01",
          "explanation": "Giải thích ngắn gọn tại sao đúng."
        }}
      ]
    }}
    """

    try:
        raw_json = call_llm_json(
            prompt=compact_text_for_llm(cleaned_text),
            system_prompt=system_prompt,
            provider=provider if provider is not None else provider_for("ai1"),
            max_tokens=4000,
        )

        quiz_data = json.loads(raw_json)
        return quiz_data

    except json.JSONDecodeError as e:
        print(f"Lỗi khi ép kiểu JSON Quiz (độ dài nội dung: {len(raw_json) if 'raw_json' in locals() else 0} ký tự).")
        return {"quiz": []}
    except Exception as e:
        print(f"Lỗi gọi LLM API ({type(e).__name__}).")
        return {"quiz": []}

# --- Block code test nhanh độc lập ---
if __name__ == "__main__":
    # Giả định text và map đã có từ bước trước
    sample_text = "Mạng đa tầng Perceptron (MLP) bao gồm các tầng ẩn. Backpropagation dùng đạo hàm..."
    sample_knowledge_map = {
        "sections": [
            {"id": "SEC_01", "title": "Mạng đa tầng Perceptron"},
            {"id": "SEC_02", "title": "Lan truyền ngược"}
        ]
    }

    print("Đang sinh Quiz chẩn đoán...")
    quiz_result = generate_diagnostic_quiz(sample_text, sample_knowledge_map, num_questions=2)
    print(json.dumps(quiz_result, indent=2, ensure_ascii=False))