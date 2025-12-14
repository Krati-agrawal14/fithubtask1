from fastapi import APIRouter, Depends, HTTPException, status
from app.schemas.plan import PlanCreate, PlanUpdate, PlanResponse, PlanPreview, SubscribeRequest
from app.database import get_database
from app.utils.dependencies import get_current_user, get_current_trainer
from bson import ObjectId
from datetime import datetime
from typing import List

router = APIRouter(prefix="/plans", tags=["Plans"])


@router.post("/", response_model=PlanResponse, status_code=status.HTTP_201_CREATED)
async def create_plan(plan_data: PlanCreate, current_user: dict = Depends(get_current_trainer)):
    db = get_database()
    
    plan_dict = {
        "title": plan_data.title,
        "description": plan_data.description,
        "price": plan_data.price,
        "duration": plan_data.duration,
        "trainer_id": str(current_user["_id"]),
        "trainer_name": current_user["name"],
        "created_at": datetime.utcnow(),
        "updated_at": datetime.utcnow()
    }
    
    result = await db.plans.insert_one(plan_dict)
    plan_dict["_id"] = result.inserted_id
    
    return PlanResponse(
        id=str(plan_dict["_id"]),
        title=plan_dict["title"],
        description=plan_dict["description"],
        price=plan_dict["price"],
        duration=plan_dict["duration"],
        trainer_id=plan_dict["trainer_id"],
        trainer_name=plan_dict["trainer_name"],
        created_at=plan_dict["created_at"],
        updated_at=plan_dict["updated_at"]
    )


@router.get("/", response_model=List[PlanPreview])
async def get_all_plans():
    db = get_database()
    plans = await db.plans.find().to_list(length=None)
    
    return [
        PlanPreview(
            id=str(plan["_id"]),
            title=plan["title"],
            price=plan["price"],
            trainer_id=plan["trainer_id"],
            trainer_name=plan["trainer_name"],
            duration=plan["duration"]
        )
        for plan in plans
    ]


@router.get("/feed", response_model=List[PlanResponse])
async def get_personalized_feed(current_user: dict = Depends(get_current_user)):
    db = get_database()
    following = current_user.get("following", [])
    
    plans = await db.plans.find({"trainer_id": {"$in": following}}).to_list(length=None)
    
    return [
        PlanResponse(
            id=str(plan["_id"]),
            title=plan["title"],
            description=plan["description"],
            price=plan["price"],
            duration=plan["duration"],
            trainer_id=plan["trainer_id"],
            trainer_name=plan["trainer_name"],
            created_at=plan["created_at"],
            updated_at=plan["updated_at"]
        )
        for plan in plans
    ]


@router.get("/my-plans", response_model=List[PlanResponse])
async def get_my_plans(current_user: dict = Depends(get_current_trainer)):
    db = get_database()
    plans = await db.plans.find({"trainer_id": str(current_user["_id"])}).to_list(length=None)
    
    return [
        PlanResponse(
            id=str(plan["_id"]),
            title=plan["title"],
            description=plan["description"],
            price=plan["price"],
            duration=plan["duration"],
            trainer_id=plan["trainer_id"],
            trainer_name=plan["trainer_name"],
            created_at=plan["created_at"],
            updated_at=plan["updated_at"]
        )
        for plan in plans
    ]


@router.get("/{plan_id}")
async def get_plan_details(plan_id: str, current_user: dict = Depends(get_current_user)):
    db = get_database()
    
    if not ObjectId.is_valid(plan_id):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid plan ID")
    
    plan = await db.plans.find_one({"_id": ObjectId(plan_id)})
    if not plan:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Plan not found")
    
    subscribed_plans = current_user.get("subscribed_plans", [])
    is_subscribed = plan_id in subscribed_plans
    is_owner = str(current_user["_id"]) == plan["trainer_id"]
    
    if not is_subscribed and not is_owner:
        return PlanPreview(
            id=str(plan["_id"]),
            title=plan["title"],
            price=plan["price"],
            trainer_id=plan["trainer_id"],
            trainer_name=plan["trainer_name"],
            duration=plan["duration"]
        )
    
    return PlanResponse(
        id=str(plan["_id"]),
        title=plan["title"],
        description=plan["description"],
        price=plan["price"],
        duration=plan["duration"],
        trainer_id=plan["trainer_id"],
        trainer_name=plan["trainer_name"],
        created_at=plan["created_at"],
        updated_at=plan["updated_at"]
    )


@router.put("/{plan_id}", response_model=PlanResponse)
async def update_plan(
    plan_id: str,
    plan_data: PlanUpdate,
    current_user: dict = Depends(get_current_trainer)
):
    db = get_database()
    
    if not ObjectId.is_valid(plan_id):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid plan ID")
    
    plan = await db.plans.find_one({"_id": ObjectId(plan_id)})
    if not plan:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Plan not found")
    
    if plan["trainer_id"] != str(current_user["_id"]):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only update your own plans"
        )
    
    update_data = {k: v for k, v in plan_data.dict(exclude_unset=True).items() if v is not None}
    update_data["updated_at"] = datetime.utcnow()
    
    await db.plans.update_one({"_id": ObjectId(plan_id)}, {"$set": update_data})
    
    updated_plan = await db.plans.find_one({"_id": ObjectId(plan_id)})
    
    return PlanResponse(
        id=str(updated_plan["_id"]),
        title=updated_plan["title"],
        description=updated_plan["description"],
        price=updated_plan["price"],
        duration=updated_plan["duration"],
        trainer_id=updated_plan["trainer_id"],
        trainer_name=updated_plan["trainer_name"],
        created_at=updated_plan["created_at"],
        updated_at=updated_plan["updated_at"]
    )


@router.delete("/{plan_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_plan(plan_id: str, current_user: dict = Depends(get_current_trainer)):
    db = get_database()
    
    if not ObjectId.is_valid(plan_id):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid plan ID")
    
    plan = await db.plans.find_one({"_id": ObjectId(plan_id)})
    if not plan:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Plan not found")
    
    if plan["trainer_id"] != str(current_user["_id"]):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only delete your own plans"
        )
    
    await db.plans.delete_one({"_id": ObjectId(plan_id)})
    return None


@router.post("/subscribe", status_code=status.HTTP_200_OK)
async def subscribe_to_plan(
    subscribe_data: SubscribeRequest,
    current_user: dict = Depends(get_current_user)
):
    db = get_database()
    
    if not ObjectId.is_valid(subscribe_data.plan_id):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid plan ID")
    
    plan = await db.plans.find_one({"_id": ObjectId(subscribe_data.plan_id)})
    if not plan:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Plan not found")
    
    subscribed_plans = current_user.get("subscribed_plans", [])
    if subscribe_data.plan_id in subscribed_plans:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Already subscribed to this plan"
        )
    
    await db.users.update_one(
        {"_id": current_user["_id"]},
        {"$push": {"subscribed_plans": subscribe_data.plan_id}}
    )
    
    return {"message": "Successfully subscribed to plan", "plan_id": subscribe_data.plan_id}