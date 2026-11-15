import os
from motor.motor_asyncio import AsyncIOMotorClient
from dotenv import load_dotenv

# 1. Tự động đọc dữ liệu từ file .env
load_dotenv()

# 2. Lấy đường dẫn kết nối từ file .env (đổi tên thành MONGO_URI cho khớp với file .env)
MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017")

# 3. Khởi tạo client kết nối bất đồng bộ
client = AsyncIOMotorClient(MONGO_URI)

# 4. Tạo database riêng cho dự án
db = client.adaptive_quiz_db

# 5. GIỮ NGUYÊN các Collection của bạn để các file API khác import không bị lỗi
questions_collection = db.get_collection("questions")
sessions_collection = db.get_collection("quiz_sessions")
chat_history_collection = db.get_collection("chat_history")

# tạo bảng quản lý người dùng
users_collection = db.get_collection("users")