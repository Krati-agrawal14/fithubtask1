from fastapi import APIRouter, HTTPException, status
from app.schemas.user import UserCreate, UserLogin, Token, UserResponse
from app.database import get_database
from app.utils.security import get_password_hash, verify_password, create_access_token
from bson import ObjectId
from datetime import datetime

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/signup", response_model=Token, status_code=status.HTTP_201_CREATED)
async def signup(user_data: UserCreate):
    db = get_database()
    
    existing_user = await db.users.find_one({"email": user_data.email})
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )
    
    hashed_password = get_password_hash(user_data.password)
    
    user_dict = {
        "email": user_data.email,
        "name": user_data.name,
        "is_trainer": user_data.is_trainer,
        "password": hashed_password,
        "following": [],
        "subscribed_plans": [],
        "created_at": datetime.utcnow()
    }
    
    result = await db.users.insert_one(user_dict)
    user_dict["_id"] = result.inserted_id
    
    access_token = create_access_token(data={"sub": str(result.inserted_id)})
    
    user_response = UserResponse(
        id=str(user_dict["_id"]),
        email=user_dict["email"],
        name=user_dict["name"],
        is_trainer=user_dict["is_trainer"],
        following=user_dict["following"],
        subscribed_plans=user_dict["subscribed_plans"],
        created_at=user_dict["created_at"]
    )
    
    return Token(access_token=access_token, user=user_response)


@router.post("/login", response_model=Token)
async def login(credentials: UserLogin):
    db = get_database()
    
    user = await db.users.find_one({"email": credentials.email})
    if not user or not verify_password(credentials.password, user["password"]):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password"
        )
    
    access_token = create_access_token(data={"sub": str(user["_id"])})
    
    user_response = UserResponse(
        id=str(user["_id"]),
        email=user["email"],
        name=user["name"],
        is_trainer=user["is_trainer"],
        following=user.get("following", []),
        subscribed_plans=user.get("subscribed_plans", []),
        created_at=user["created_at"]
    )
    
    return Token(access_token=access_token, user=user_response)