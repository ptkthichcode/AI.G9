from fastapi import APIRouter, HTTPException
from fastapi.encoders import jsonable_encoder
from bson import ObjectId
from typing import Dict

from backend.app.schemas import QuizSessionCreate, QuizSessionInDB, Question
from backend.app.db.database import get_database
# Import hàm gọi Mock AI
from backend.app.services.ai_service import generate_questions_from_ai

router = APIRouter()

@router.post("/start")
async def start_quiz(session_data: QuizSessionCreate):
    # 1. Gọi Mock AI sinh câu hỏi (Thành viên làm AI sẽ kết nối Gemini/OpenAI sau)
    raw_ai_questions = await generate_questions_from_ai(
        topic=session_data.topic,
        total_questions=session_data.total_questions
    )
    parsed_questions = [Question(**q) for q in raw_ai_questions]
    sessions_collection = get_database().get_collection("quiz_sessions")

    # 2. Khởi tạo phiên làm bài kèm danh sách câu hỏi
    new_session = QuizSessionInDB(
        user_id=session_data.user_id,
        topic=session_data.topic,
        questions=parsed_questions,
        status="in_progress",
        score=0
    )

    # 3. Chuyển đổi và lưu vào MongoDB
    session_dict = jsonable_encoder(new_session)
    result = await sessions_collection.insert_one(session_dict)

    if not result.inserted_id:
        raise HTTPException(status_code=500, detail="Lỗi khi lưu vào Database")

    return {
        "message": "Tạo phiên trắc nghiệm thành công",
        "session_id": str(result.inserted_id),
        "topic": new_session.topic,
        "questions_count": len(parsed_questions),
        "status": new_session.status
    }


@router.post("/{session_id}/submit")
async def submit_quiz(session_id: str, user_answers: Dict[str, str]):
    """
    API Nộp bài:
    - Receive user_answers: {"question_id_1": "A", "question_id_2": "B"}
    - So sánh đáp án, tính điểm, lưu lại lịch sử trả lời và cập nhật trạng thái vào MongoDB.
    """
    try:
        obj_id = ObjectId(session_id)
    except Exception:
        raise HTTPException(status_code=400, detail="session_id không đúng định dạng ObjectId")

    # Tìm phiên làm bài trong MongoDB
    sessions_collection = get_database().get_collection("quiz_sessions")
    session = await sessions_collection.find_one({"_id": obj_id})
    if not session:
        raise HTTPException(status_code=404, detail="Không tìm thấy phiên làm bài")

    # Chấm điểm và lưu đáp án chi tiết
    correct_count = 0
    questions = session.get("questions", [])

    for q in questions:
        q_id = q.get("question_id")
        user_ans = user_answers.get(q_id)

        # Lưu đáp án của học sinh vào database
        q["user_answer"] = user_ans

        # So sánh xem đúng hay sai
        if user_ans and user_ans.upper() == q.get("correct_answer", "").upper():
            q["is_correct"] = True
            correct_count += 1
        else:
            q["is_correct"] = False

    total_q = len(questions)
    calculated_score = round((correct_count / total_q) * 10, 2) if total_q > 0 else 0.0

    # Cập nhật kết quả bài làm vào DB (Lưu cả mảng questions đã được cập nhật)
    await sessions_collection.update_one(
        {"_id": obj_id},
        {
            "$set": {
                "score": calculated_score,
                "status": "completed",
                "questions": questions  # <--- Dòng này giúp lưu lại chi tiết câu nào đúng/sai
            }
        }
    )

    return {
        "message": "Nộp bài thành công",
        "session_id": session_id,
        "correct_answers": f"{correct_count}/{total_q}",
        "score": calculated_score,
        "status": "completed"
    }