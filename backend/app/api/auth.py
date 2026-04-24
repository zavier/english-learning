from typing import Any

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.db.database import get_db
from app.auth.auth import (
    get_password_hash,
    verify_password,
    create_access_token,
    create_refresh_token,
    get_current_user,
    get_current_user_from_refresh,
)
from app.models.user import User
from app.schemas.user import (
    UserCreate,
    UserLogin,
    Token,
    TokenRefresh,
    UserResponse,
    UserUpdate,
    PasswordChange,
)
from app.core.exceptions import (
    BusinessError,
    NotFoundError,
    AuthenticationError,
    AuthorizationError,
    ValidationError,
    logger,
)

router = APIRouter()


@router.post("/register", response_model=dict[str, Any])
async def register(
    user_data: UserCreate,
    db: AsyncSession = Depends(get_db)
) -> dict[str, Any]:
    """
    用户注册

    Args:
        user_data: 用户注册数据
        db: 数据库会话

    Returns:
        dict: 注册成功消息和用户ID

    Raises:
        ValidationError: 密码不匹配或邮箱已被注册
    """
    if user_data.password != user_data.confirm_password:
        raise ValidationError(
            message="两次输入的密码不一致",
            details={"field": "confirm_password"}
        )

    result = await db.execute(
        select(User).where(User.email == user_data.email)
    )
    existing_user = result.scalar_one_or_none()

    if existing_user:
        raise BusinessError(
            message="该邮箱已被注册",
            error_code="EMAIL_ALREADY_REGISTERED",
            details={"email": user_data.email}
        )

    hashed_password = get_password_hash(user_data.password)
    user = User(
        email=user_data.email,
        hashed_password=hashed_password
    )

    db.add(user)
    await db.commit()
    await db.refresh(user)

    logger.info(f"User registered successfully: {user.email}")

    return {"message": "注册成功", "user_id": user.id}


@router.post("/login", response_model=Token)
async def login(
    data: UserLogin,
    db: AsyncSession = Depends(get_db)
) -> Token:
    """
    用户登录

    Args:
        data: 登录数据（邮箱和密码）
        db: 数据库会话

    Returns:
        Token: 访问令牌和刷新令牌

    Raises:
        AuthenticationError: 邮箱或密码错误
        AuthorizationError: 账户已被禁用
    """
    result = await db.execute(
        select(User).where(User.email == data.email)
    )
    user = result.scalar_one_or_none()

    if not user or not verify_password(data.password, user.hashed_password):
        raise AuthenticationError(
            message="邮箱或密码错误",
            details={"email": data.email}
        )

    if not user.is_active:
        raise AuthorizationError(
            message="账户已被禁用",
            details={"user_id": user.id}
        )

    access_token = create_access_token(data={"sub": user.id})
    refresh_token = create_refresh_token(data={"sub": user.id})

    logger.info(f"User logged in: {user.email}")

    return Token(
        access_token=access_token,
        refresh_token=refresh_token,
        token_type="bearer"
    )


@router.post("/refresh", response_model=Token)
async def refresh_token(
    data: TokenRefresh,
    db: AsyncSession = Depends(get_db)
) -> Token:
    """
    刷新访问令牌

    使用刷新令牌获取新的访问令牌。

    Args:
        data: 刷新令牌数据
        db: 数据库会话

    Returns:
        Token: 新的访问令牌和刷新令牌

    Raises:
        AuthenticationError: 刷新令牌无效
    """
    user = await get_current_user_from_refresh(data.refresh_token, db)

    access_token = create_access_token(data={"sub": user.id})
    new_refresh_token = create_refresh_token(data={"sub": user.id})

    logger.debug(f"Token refreshed for user: {user.email}")

    return Token(
        access_token=access_token,
        refresh_token=new_refresh_token,
        token_type="bearer"
    )


@router.post("/logout")
async def logout(
    current_user: User = Depends(get_current_user)
) -> dict[str, str]:
    """
    退出登录

    客户端需要自行清除 token，此处仅记录日志。

    Args:
        current_user: 当前认证用户

    Returns:
        dict: 退出成功消息
    """
    logger.info(f"User logged out: {current_user.email}")
    return {"message": "退出成功"}


@router.get("/profile", response_model=UserResponse)
async def get_profile(
    current_user: User = Depends(get_current_user)
) -> UserResponse:
    """
    获取用户信息

    Args:
        current_user: 当前认证用户

    Returns:
        UserResponse: 用户信息
    """
    return UserResponse(
        id=current_user.id,
        email=current_user.email,
        nickname=current_user.nickname or "",
        phone=current_user.phone or "",
        bio=current_user.bio or "",
        current_level=current_user.current_level,
        total_questions=current_user.total_questions,
        accuracy=current_user.get_accuracy(),
        api_quota=current_user.api_quota,
        api_used=current_user.api_used,
        streak=current_user.streak,
        created_at=current_user.created_at,
    )


@router.put("/profile")
async def update_profile(
    data: UserUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
) -> dict[str, str]:
    """
    更新用户信息

    Args:
        data: 用户更新数据
        current_user: 当前认证用户
        db: 数据库会话

    Returns:
        dict: 更新成功消息
    """
    if data.nickname is not None:
        current_user.nickname = data.nickname
    if data.phone is not None:
        current_user.phone = data.phone
    if data.bio is not None:
        current_user.bio = data.bio

    await db.commit()
    logger.info(f"User profile updated: {current_user.email}")

    return {"message": "更新成功"}


@router.post("/change-password")
async def change_password(
    data: PasswordChange,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
) -> dict[str, str]:
    """
    修改密码

    Args:
        data: 密码修改数据
        current_user: 当前认证用户
        db: 数据库会话

    Returns:
        dict: 修改成功消息

    Raises:
        ValidationError: 当前密码错误或新密码不匹配
    """
    if not verify_password(data.current_password, current_user.hashed_password):
        raise ValidationError(
            message="当前密码错误",
            details={"field": "current_password"}
        )

    if data.new_password != data.confirm_password:
        raise ValidationError(
            message="两次输入的新密码不一致",
            details={"field": "confirm_password"}
        )

    current_user.hashed_password = get_password_hash(data.new_password)
    await db.commit()

    logger.info(f"Password changed for user: {current_user.email}")

    return {"message": "密码修改成功"}
