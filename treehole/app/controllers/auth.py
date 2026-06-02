"""
认证控制器
处理用户注册、登录、信息管理等HTTP请求
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.models.database import get_db
from app.schemas.auth import UserRegister, UserLogin, Token, UserResponse, UserUpdate
from app.services.auth_service import AuthService
from app.dependencies import get_current_user
from app.models.user import User

router = APIRouter(prefix="/auth", tags=["认证"])


@router.post("/register", response_model=UserResponse)
async def register(user_data: UserRegister, db: Session = Depends(get_db)):
    """用户注册"""
    user = AuthService.register(
        db=db,
        username=user_data.username,
        password=user_data.password,
        nickname=user_data.nickname,
        email=user_data.email
    )
    return user


@router.post("/login", response_model=Token)
async def login(user_data: UserLogin, db: Session = Depends(get_db)):
    """用户登录"""
    result = AuthService.login(
        db=db,
        username=user_data.username,
        password=user_data.password
    )
    return result


@router.get("/me", response_model=UserResponse)
async def get_me(current_user: User = Depends(get_current_user)):
    """获取当前用户信息"""
    return current_user


@router.put("/me", response_model=UserResponse)
async def update_me(
    user_update: UserUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """更新当前用户信息"""
    user = AuthService.update_user(
        db=db,
        user_id=current_user.id,
        **user_update.dict(exclude_unset=True)
    )
    return user
