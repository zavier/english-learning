from datetime import datetime, timedelta
from typing import Any, Optional

from jose import JWTError, jwt
import bcrypt
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.core.config import settings
from app.core.exceptions import (
    AuthenticationError,
    AuthorizationError,
    NotFoundError,
    BusinessError,
    logger
)
from app.db.database import get_db
from app.models.user import User

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/auth/login")


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    验证密码是否匹配

    Args:
        plain_password: 明文密码
        hashed_password: 哈希后的密码

    Returns:
        bool: 是否匹配
    """
    try:
        return bcrypt.checkpw(
            plain_password.encode("utf-8"),
            hashed_password.encode("utf-8")
        )
    except (ValueError, TypeError) as e:
        logger.warning(f"Password verification failed: {e}")
        return False


def get_password_hash(password: str) -> str:
    """
    生成密码哈希

    Args:
        password: 明文密码

    Returns:
        str: 哈希后的密码字符串
    """
    salt: bytes = bcrypt.gensalt()
    hashed: bytes = bcrypt.hashpw(password.encode("utf-8"), salt)
    return hashed.decode("utf-8")


def create_access_token(
    data: dict[str, Any],
    expires_delta: Optional[timedelta] = None
) -> str:
    """
    创建访问令牌

    Args:
        data: 要编码到令牌中的数据
        expires_delta: 过期时间增量，如果为 None 则使用默认值

    Returns:
        str: JWT 访问令牌
    """
    to_encode: dict[str, Any] = data.copy()

    if "sub" in to_encode:
        to_encode["sub"] = str(to_encode["sub"])

    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(
            minutes=settings.access_token_expire_minutes
        )

    to_encode.update({"exp": expire, "type": "access"})

    encoded_jwt: str = jwt.encode(
        to_encode,
        settings.secret_key,
        algorithm=settings.algorithm
    )

    return encoded_jwt


def create_refresh_token(data: dict[str, Any]) -> str:
    """
    创建刷新令牌

    Args:
        data: 要编码到令牌中的数据

    Returns:
        str: JWT 刷新令牌
    """
    expires = timedelta(days=settings.refresh_token_expire_days)
    to_encode: dict[str, Any] = data.copy()
    to_encode["type"] = "refresh"

    return create_access_token(to_encode, expires_delta=expires)


def decode_token(token: str) -> dict[str, Any]:
    """
    解码 JWT 令牌

    Args:
        token: JWT 令牌字符串

    Returns:
        dict: 解码后的载荷数据

    Raises:
        AuthenticationError: 令牌无效或已过期
    """
    try:
        payload: dict[str, Any] = jwt.decode(
            token,
            settings.secret_key,
            algorithms=[settings.algorithm]
        )
        return payload
    except JWTError as e:
        raise AuthenticationError(
            message="令牌无效或已过期",
            details={"error": str(e)}
        )


async def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: AsyncSession = Depends(get_db)
) -> User:
    """
    获取当前认证用户

    这是一个 FastAPI 依赖项，用于从 JWT 令牌中获取当前用户。

    Args:
        token: JWT 访问令牌（从 Authorization 头获取）
        db: 数据库会话

    Returns:
        User: 当前认证的用户对象

    Raises:
        AuthenticationError: 令牌无效或用户不存在
        AuthorizationError: 用户账户已被禁用
    """
    credentials_exception = AuthenticationError(
        message="无法验证凭据",
        details={"error": "Invalid or missing authentication credentials"}
    )

    try:
        payload = decode_token(token)

        token_type = payload.get("type")
        if token_type != "access":
            raise AuthenticationError(
                message="无效的令牌类型",
                details={"expected": "access", "got": token_type}
            )

        user_id_str: Optional[str] = payload.get("sub")
        if user_id_str is None:
            raise credentials_exception

        user_id = int(user_id_str)

    except (JWTError, ValueError) as e:
        raise AuthenticationError(
            message="令牌格式无效",
            details={"error": str(e)}
        )

    result = await db.execute(
        select(User).where(User.id == user_id)
    )
    user: Optional[User] = result.scalar_one_or_none()

    if user is None:
        raise NotFoundError(
            message="用户不存在",
            resource_type="user",
            resource_id=user_id
        )

    if not user.is_active:
        raise AuthorizationError(
            message="账户已被禁用",
            details={"user_id": user_id}
        )

    return user


async def get_current_user_from_refresh(
    refresh_token: str,
    db: AsyncSession
) -> User:
    """
    从刷新令牌获取用户

    用于令牌刷新端点。

    Args:
        refresh_token: JWT 刷新令牌
        db: 数据库会话

    Returns:
        User: 用户对象

    Raises:
        AuthenticationError: 刷新令牌无效或用户不存在
    """
    try:
        payload = decode_token(refresh_token)

        token_type = payload.get("type")
        if token_type != "refresh":
            raise AuthenticationError(
                message="无效的令牌类型",
                details={"expected": "refresh", "got": token_type}
            )

        user_id_str: Optional[str] = payload.get("sub")
        if user_id_str is None:
            raise AuthenticationError(message="无效的刷新令牌")

        user_id = int(user_id_str)

    except (JWTError, ValueError) as e:
        raise AuthenticationError(
            message="无效的刷新令牌",
            details={"error": str(e)}
        )

    result = await db.execute(
        select(User).where(User.id == user_id)
    )
    user: Optional[User] = result.scalar_one_or_none()

    if user is None or not user.is_active:
        raise AuthenticationError(
            message="用户不存在或已被禁用",
            details={"user_id": user_id}
        )

    return user


async def get_current_active_user(
    current_user: User = Depends(get_current_user)
) -> User:
    """
    获取当前活跃用户（额外检查）

    这是一个额外的依赖项，确保用户不仅已认证，而且账户活跃。

    Args:
        current_user: 从 get_current_user 获取的用户

    Returns:
        User: 活跃用户对象

    Raises:
        AuthorizationError: 用户账户已被禁用
    """
    if not current_user.is_active:
        raise AuthorizationError(
            message="账户已被禁用",
            details={"user_id": current_user.id}
        )

    return current_user


def check_api_quota(user: User) -> None:
    """
    检查用户 API 配额

    Args:
        user: 用户对象

    Raises:
        BusinessError: API 配额已用完
    """
    if user.api_used >= user.api_quota:
        raise BusinessError(
            message="API 配额已用完，请升级或等待重置",
            error_code="QUOTA_EXCEEDED",
            details={
                "used": user.api_used,
                "quota": user.api_quota
            }
        )
