import uuid
from typing import List

async def generate_questions_from_ai(topic: str, total_questions: int) -> List[dict]:
    """
    Hàm gọi AI để sinh câu hỏi trắc nghiệm.
    (Tạm thời trả về Mock Data, Tuần sau sẽ thay bằng API OpenAI/Gemini thật)
    """
    questions = []
    for i in range(total_questions):
        questions.append({
            "question_id": str(uuid.uuid4()),  # Tạo ID ngẫu nhiên cho mỗi câu
            "content": f"Câu hỏi sinh bởi AI số {i+1} về chủ đề: {topic}?",
            "options": [
                {"key": "A", "text": "Định nghĩa cơ bản"},
                {"key": "B", "text": "Ứng dụng thực tế"},
                {"key": "C", "text": "Công thức toán học"},
                {"key": "D", "text": "Lịch sử phát triển"}
            ],
            "correct_answer": "A"  # Mặc định đáp án A để test
        })
    return questions

async def get_chat_response_from_ai(user_message: str) -> str:
    """
    Mock Data: Giả lập AI trả lời tin nhắn của học sinh.
    Thành viên AI sẽ thay code gọi Gemini vào đây.
    """
    return f"Đây là phản hồi giả lập từ AI cho câu hỏi: '{user_message}'. (Phần này sẽ được thay bằng AI thật sau)."