from fastapi import APIRouter, HTTPException, Depends
from fastapi.encoders import jsonable_encoder
from bson import ObjectId
from typing import Dict
from pydantic import BaseModel

from backend.app.schemas import QuizSessionCreate, QuizSessionInDB, Question
from backend.app.db.database import sessions_collection
# Import hàm gọi Mock AI
from backend.app.services.ai_service import generate_questions_from_ai
from backend.app.routes.auth import get_current_user

class QuizStartRequest(BaseModel):
    topic: str
    difficulty: str = "normal"
    num_questions: int = 10

class QuizSubmitRequest(BaseModel):
    answers: Dict[str, str] # Ví dụ: {"q1": "A", "q2": "B"}

router = APIRouter()

@router.post("/start")
async def start_quiz(session_data: QuizSessionCreate, current_user: str = Depends(get_current_user)):
    """
    Tạo bài thi mới. Gắn chặt bài thi này với tài khoản đang đăng nhập qua Token.
    """
    # 1. Gọi Mock AI sinh câu hỏi
    raw_ai_questions = await generate_questions_from_ai(
        topic=session_data.topic,
        total_questions=session_data.total_questions
    )
    parsed_questions = [Question(**q) for q in raw_ai_questions]

    # 2. Khởi tạo phiên làm bài kèm danh sách câu hỏi
    # BẢO MẬT: Bỏ qua user_id gửi từ Frontend, tự động gán user_id bằng current_user từ Token
    new_session = QuizSessionInDB(
        user_id=current_user,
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
async def submit_quiz(session_id: str, user_answers: Dict[str, str], current_user: str = Depends(get_current_user)):
    """
    API Nộp bài:
    Chỉ cho phép tài khoản nào tạo bài thi đó mới được quyền nộp bài.
    """
    try:
        obj_id = ObjectId(session_id)
    except Exception:
        raise HTTPException(status_code=400, detail="session_id không đúng định dạng ObjectId")

    # 1. Tìm phiên làm bài trong MongoDB
    session = await sessions_collection.find_one({"_id": obj_id})
    if not session:
        raise HTTPException(status_code=404, detail="Không tìm thấy phiên làm bài")

    # 2. BẢO MẬT: Kiểm tra xem user đang đăng nhập có phải chủ nhân bài thi không
    if session.get("user_id") != current_user:
        raise HTTPException(status_code=403, detail="Bạn không có quyền nộp bài thi này")

    # Chặn nộp bài nhiều lần
    if session.get("status") == "completed":
        raise HTTPException(status_code=400, detail="Bài thi này đã được nộp")

    # 3. Chấm điểm và lưu đáp án chi tiết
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

    # 4. Cập nhật kết quả bài làm vào DB
    await sessions_collection.update_one(
        {"_id": obj_id},
        {
            "$set": {
                "score": calculated_score,
                "status": "completed",
                "questions": questions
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

@router.get("/history")
async def get_quiz_history(current_user: str = Depends(get_current_user)):
    """
    Lấy danh sách lịch sử làm bài của học sinh ĐANG ĐĂNG NHẬP (xác thực qua Token).
    """
    # Tìm tất cả các bài làm của user này
    cursor = sessions_collection.find({"user_id": current_user}).sort("_id", -1)
    history_list = await cursor.to_list(length=100)

    # Định dạng lại kết quả trả về cho Frontend dễ dùng
    formatted_history = []
    for session in history_list:
        formatted_history.append({
            "session_id": str(session["_id"]),
            "topic": session.get("topic", "Không rõ chủ đề"),
            "status": session["status"],
            "score": session.get("score", 0),
            "total_questions": len(session.get("questions", [])),
            "created_at": session["_id"].generation_time.isoformat()
        })

    return {"user_id": current_user, "history": formatted_history}