from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional
from bson import ObjectId
from datetime import datetime

from backend.app.db.database import get_database
from backend.app.services.ai_service import get_chat_response_from_ai

router = APIRouter()

# Schema nhận dữ liệu từ người dùng gửi lên
class ChatMessageRequest(BaseModel):
    session_id: Optional[str] = None  # Truyền null nếu là tin nhắn đầu tiên
    user_id: str
    message: str

@router.post("/send")
async def send_chat_message(req: ChatMessageRequest):
    # 1. Gọi AI để lấy câu trả lời
    ai_reply = await get_chat_response_from_ai(req.message)
    chat_collection = get_database().get_collection("chat_sessions")

    # 2. Tạo cấu trúc tin nhắn (Lưu cả người gửi và AI)
    timestamp = datetime.utcnow().isoformat()
    user_msg = {"sender": "user", "text": req.message, "timestamp": timestamp}
    ai_msg = {"sender": "ai", "text": ai_reply, "timestamp": timestamp}

    # 3. Lưu vào Database
    if req.session_id:
        # Nếu đã có phiên chat -> Thêm tin nhắn vào mảng messages cũ
        try:
            obj_id = ObjectId(req.session_id)
        except Exception:
            raise HTTPException(status_code=400, detail="session_id không hợp lệ")

        result = await chat_collection.update_one(
            {"_id": obj_id},
            {"$push": {"messages": {"$each": [user_msg, ai_msg]}}}
        )
        if result.matched_count == 0:
            raise HTTPException(status_code=404, detail="Không tìm thấy phiên chat")

        current_session_id = req.session_id
    else:
        # Nếu chưa có phiên chat -> Tạo phiên mới
        new_session = {
            "user_id": req.user_id,
            "messages": [user_msg, ai_msg],
            "created_at": timestamp
        }
        insert_result = await chat_collection.insert_one(new_session)
        current_session_id = str(insert_result.inserted_id)

    return {
        "session_id": current_session_id,
        "reply": ai_reply
    }

@router.get("/{session_id}")
async def get_chat_history(session_id: str):
    """
    API lấy lại toàn bộ lịch sử tin nhắn của một phiên chat.
    """
    try:
        obj_id = ObjectId(session_id)
    except Exception:
        raise HTTPException(status_code=400, detail="session_id không hợp lệ")

    chat_collection = get_database().get_collection("chat_sessions")
    session = await chat_collection.find_one({"_id": obj_id})
    if not session:
        raise HTTPException(status_code=404, detail="Không tìm thấy lịch sử chat")

    # Ép kiểu ObjectId thành string để trả về JSON
    session["_id"] = str(session["_id"])
    return session