from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.core.security import get_current_user
from app.schemas.user import UserResponse, UserBase
from app.models.user import User
from app.services.user_service import UserService

router = APIRouter()

@router.get("/profile", response_model=UserResponse)
async def get_profile(current_user: User = Depends(get_current_user)):
    return UserResponse.model_validate(current_user)

@router.put("/profile", response_model=UserResponse)
async def update_profile(
    profile: UserBase,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    user_service = UserService(db)
    user = await user_service.get_user_by_id(current_user.id)
    if not user:
        raise HTTPException(status_code=404, detail="用户不存在")
    user.username = profile.username
    user.email = profile.email
    user.phone = profile.phone
    await db.commit()
    await db.refresh(user)
    return UserResponse.model_validate(user) 