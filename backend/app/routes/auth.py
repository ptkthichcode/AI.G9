from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from pydantic import BaseModel, Field
import bcrypt
import jwt
from datetime import datetime, timedelta
from backend.app.db.database import users_collection

router = APIRouter()

# --- CẤU HÌNH BẢO MẬT ---
SECRET_KEY = "your_super_secret_key_change_this_in_production"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60 * 24 # Token có hiệu lực trong 24 giờ

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")

# --- KHUNG DỮ LIỆU ---
class UserRegister(BaseModel):
    username: str
    password: str = Field(..., max_length=50)

# --- HÀM KIỂM TRA TOKEN ---
async def get_current_user(token: str = Depends(oauth2_scheme)):
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub")
        if username is None:
            raise HTTPException(status_code=401, detail="Token không hợp lệ")
        return username
    except jwt.PyJWTError:
        raise HTTPException(status_code=401, detail="Token không hợp lệ hoặc đã hết hạn")

# --- API ĐĂNG KÝ ---
@router.post("/register")
async def register_user(user: UserRegister):
    # 1. Kiểm tra username đã tồn tại chưa
    existing_user = await users_collection.find_one({"username": user.username})
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Tên đăng nhập đã tồn tại!"
        )

    # 2. Băm mật khẩu trực tiếp bằng bcrypt
    password_bytes = user.password.encode("utf-8")[:72]
    salt = bcrypt.gensalt()
    hashed_password = bcrypt.hashpw(password_bytes, salt).decode("utf-8")

    # 3. Lưu user mới vào Database
    new_user = {
        "username": user.username,
        "password": hashed_password
    }
    await users_collection.insert_one(new_user)

    return {"message": "Đăng ký tài khoản thành công!"}

# --- API ĐĂNG NHẬP (LẤY TOKEN) ---
@router.post("/login")
async def login_user(form_data: OAuth2PasswordRequestForm = Depends()):
    # 1. Tìm user trong database
    db_user = await users_collection.find_one({"username": form_data.username})
    if not db_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Tên đăng nhập hoặc mật khẩu không chính xác!"
        )

    # 2. Kiểm tra mật khẩu
    password_bytes = form_data.password.encode("utf-8")[:72]
    hashed_bytes = db_user["password"].encode("utf-8")

    if not bcrypt.checkpw(password_bytes, hashed_bytes):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Tên đăng nhập hoặc mật khẩu không chính xác!"
        )

    # 3. Tạo JWT Access Token
    expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode = {
        "sub": db_user["username"],
        "user_id": str(db_user["_id"]),
        "exp": expire
    }
    access_token = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

    # Bắt buộc trả về access_token và token_type theo chuẩn OAuth2
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "username": db_user["username"]
    }