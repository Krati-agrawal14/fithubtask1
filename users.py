from fastapi import APIRouter, Depends, HTTPException, status
from app.schemas.user import FollowRequest, UserResponse
from app.database import get_database
from app.utils.dependencies import get_current_user, get_current_trainer
from bson import ObjectId
from typing import List

router = APIRouter(prefix="/users", tags=["Users"])


@router.post("/follow", status_code=status.HTTP_200_OK)
async def follow_trainer(
    follow_data: FollowRequest,
    current_user: dict = Depends(get_current_user)
):
    db = get_database()
    
    if not ObjectId.is_valid(follow_data.trainer_id):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid trainer ID")
    
    trainer = await db.users.find_one({"_id": ObjectId(follow_data.trainer_id)})
    if not trainer:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Trainer not found")
    
    if not trainer.get("is_trainer", False):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User is not a trainer"
        )
    
    if follow_data.trainer_id == str(current_user["_id"]):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot follow yourself"
        )
    
    following = current_user.get("following", [])
    if follow_data.trainer_id in following:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Already following this trainer"
        )
    
    await db.users.update_one(
        {"_id": current_user["_id"]},
        {"$push": {"following": follow_data.trainer_id}}
    )
    
    return {"message": "Successfully followed trainer", "trainer_id": follow_data.trainer_id}


@router.post("/unfollow", status_code=status.HTTP_200_OK)
async def unfollow_trainer(
    follow_data: FollowRequest,
    current_user: dict = Depends(get_current_user)
):
    db = get_database()
    
    following = current_user.get("following", [])
    if follow_data.trainer_id not in following:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Not following this trainer"
        )
    
    await db.users.update_one(
        {"_id": current_user["_id"]},
        {"$pull": {"following": follow_data.trainer_id}}
    )
    
    return {"message": "Successfully unfollowed trainer", "trainer_id": follow_data.trainer_id}


@router.get("/following", response_model=List[UserResponse])
async def get_following(current_user: dict = Depends(get_current_user)):
    db = get_database()
    
    following_ids = current_user.get("following", [])
    if not following_ids:
        return []
    
    trainers = await db.users.find({
        "_id": {"$in": [ObjectId(tid) for tid in following_ids if ObjectId.is_valid(tid)]}
    }).to_list(length=None)
    
    return [
        UserResponse(
            id=str(trainer["_id"]),
            email=trainer["email"],
            name=trainer["name"],
            is_trainer=trainer["is_trainer"],
            following=trainer.get("following", []),
            subscribed_plans=trainer.get("subscribed_plans", []),
            created_at=trainer["created_at"]
        )
        for trainer in trainers
    ]


@router.get("/trainers", response_model=List[UserResponse])
async def get_all_trainers():
    db = get_database()
    
    trainers = await db.users.find({"is_trainer": True}).to_list(length=None)
    
    return [
        UserResponse(
            id=str(trainer["_id"]),
            email=trainer["email"],
            name=trainer["name"],
            is_trainer=trainer["is_trainer"],
            following=[],
            subscribed_plans=[],
            created_at=trainer["created_at"]
        )
        for trainer in trainers
    ]


@router.get("/me", response_model=UserResponse)
async def get_current_user_info(current_user: dict = Depends(get_current_user)):
    return UserResponse(
        id=str(current_user["_id"]),
        email=current_user["email"],
        name=current_user["name"],
        is_trainer=current_user["is_trainer"],
        following=current_user.get("following", []),
        subscribed_plans=current_user.get("subscribed_plans", []),
        created_at=current_user["created_at"]
    )


@router.get("/followers", response_model=List[UserResponse])
async def get_followers(current_user: dict = Depends(get_current_trainer)):
    db = get_database()
    
    trainer_id = str(current_user["_id"])
    followers = await db.users.find({"following": trainer_id}).to_list(length=None)
    
    return [
        UserResponse(
            id=str(user["_id"]),
            email=user["email"],
            name=user["name"],
            is_trainer=user["is_trainer"],
            following=user.get("following", []),
            subscribed_plans=user.get("subscribed_plans", []),
            created_at=user["created_at"]
        )
        for user in followers
    ]


@router.get("/{user_id}", response_model=UserResponse)
async def get_user_profile(user_id: str):
    db = get_database()
    
    if not ObjectId.is_valid(user_id):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid user ID")
    
    user = await db.users.find_one({"_id": ObjectId(user_id)})
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    
    return UserResponse(
        id=str(user["_id"]),
        email=user["email"],
        name=user["name"],
        is_trainer=user["is_trainer"],
        following=[],
        subscribed_plans=[],
        created_at=user["created_at"]
    )