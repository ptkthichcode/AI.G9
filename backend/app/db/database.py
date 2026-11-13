import os
from motor.motor_asyncio import AsyncIOMotorClient

# Định nghĩa đường dẫn kết nối MongoDB.
# Hiện tại dùng local, tới Tuần 4 khi deploy bạn chỉ cần đổi file .env là xong.
MONGO_URL = os.getenv("MONGO_URL", "mongodb://localhost:27017")

# Khởi tạo client kết nối bất đồng bộ
client = AsyncIOMotorClient(MONGO_URL)

# Tạo database riêng cho dự án
db = client.adaptive_quiz_db

# Định nghĩa sẵn các Collection (tương đương Bảng trong SQL)
# để các file API khác import và dùng trực tiếp
questions_collection = db.get_collection("questions")
sessions_collection = db.get_collection("quiz_sessions")
chat_history_collection = db.get_collection("chat_history")