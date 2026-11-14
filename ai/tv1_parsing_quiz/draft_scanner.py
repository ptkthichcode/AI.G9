import json
from typing import Optional
from ai.llm_client import call_llm_json, provider_for
from core.constants import VIETNAMESE_CASE_RULE

def scan_draft_progress(
    assignment_text: str,
    draft_text: str,
    provider: Optional[str] = None,
) -> dict:
    """
    Đối chiếu đề bài và bản nháp để xác định tiến độ hoàn thành,
    phục vụ việc khấu trừ thời gian lập lịch ở Nhánh B.
    """

    system_prompt = """
    Bạn là một trợ lý AI phân tích và đánh giá tiến độ bài tập.
    Nhiệm vụ của bạn là đọc Đề bài (Assignment) và Bản nháp bài làm (Draft), sau đó:
    {VIETNAMESE_CASE_RULE}
    1. Bóc tách Đề bài thành các yêu cầu nhỏ (requirements).
    2. Gán ID tuần tự cho mỗi yêu cầu (VD: REQ_01, REQ_02).
    3. Đánh giá độ khó (difficulty: EASY, MEDIUM, HARD) và ước lượng thời gian cần thiết (minutes) để làm yêu cầu đó (EASY: 30p, MEDIUM: 60p, HARD: 120p).
    4. Đối chiếu với Bản nháp xem yêu cầu đó đã được làm chưa (is_completed: true/false). Nếu bản nháp đã có nội dung giải quyết yêu cầu đó ở mức độ cơ bản, đánh dấu true.
    
    BẠN PHẢI TRẢ VỀ ĐỊNH DẠNG JSON CHÍNH XÁC NHƯ SAU:
    {
      "draft_analysis": [
        {
          "id": "REQ_01",
          "title": "Vẽ sơ đồ ERD",
          "difficulty": "HARD",
          "minutes": 120,
          "is_completed": true,
          "feedback": "Đã có sơ đồ ERD đầy đủ các thực thể."
        },
        {
          "id": "REQ_02",
          "title": "Viết script tạo bảng",
          "difficulty": "MEDIUM",
          "minutes": 60,
          "is_completed": false,
          "feedback": "Chưa thấy mã nguồn SQL tạo bảng."
        }
      ]
    }
    """.replace("{VIETNAMESE_CASE_RULE}", VIETNAMESE_CASE_RULE)

    prompt = f"""
    --- ĐỀ BÀI (ASSIGNMENT) ---
    {assignment_text}
    
    --- BẢN NHÁP (DRAFT) ---
    {draft_text}
    """

    try:
        raw_json = call_llm_json(
            prompt=prompt,
            system_prompt=system_prompt,
            provider=provider if provider is not None else provider_for("ai1"),
            max_tokens=4000,
        )

        analysis_data = json.loads(raw_json)
        return analysis_data

    except json.JSONDecodeError as e:
        print(f"Lỗi khi ép kiểu JSON Draft Scanner (độ dài nội dung: {len(raw_json) if 'raw_json' in locals() else 0} ký tự).")
        return {"draft_analysis": []}
    except Exception as e:
        print(f"Lỗi gọi LLM API ({type(e).__name__}).")
        return {"draft_analysis": []}

# --- Block code test nhanh độc lập ---
if __name__ == "__main__":
    sample_assignment = "Đề bài: 1. Vẽ sơ đồ kiến trúc hệ thống AI. 2. Code module gọi API Gemini trả về JSON. 3. Viết báo cáo phân tích Hạn chế."
    sample_draft = "Bài làm: 1. Sơ đồ kiến trúc: Hệ thống gồm 4 module, UI gọi qua REST API. Đã vẽ hình. 2. Code gọi API đã hoàn thành trong file llm_client.py."

    print("Đang đối chiếu Đề bài và Bản nháp...")
    result = scan_draft_progress(sample_assignment, sample_draft, provider="gemini")
    print(json.dumps(result, indent=2, ensure_ascii=False))