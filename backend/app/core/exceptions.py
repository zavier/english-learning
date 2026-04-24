from fastapi import HTTPException, Request, status
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from sqlalchemy.exc import SQLAlchemyError, IntegrityError, OperationalError
from typing import Any, Optional
import logging

logger = logging.getLogger(__name__)


class AppError(Exception):
    """应用程序基础异常类"""

    def __init__(
        self,
        message: str,
        status_code: int = status.HTTP_500_INTERNAL_SERVER_ERROR,
        error_code: str = "INTERNAL_ERROR",
        details: Optional[dict[str, Any]] = None
    ) -> None:
        self.message = message
        self.status_code = status_code
        self.error_code = error_code
        self.details = details or {}
        super().__init__(self.message)


class ValidationError(AppError):
    """验证错误"""

    def __init__(
        self,
        message: str = "参数验证失败",
        details: Optional[dict[str, Any]] = None
    ) -> None:
        super().__init__(
            message=message,
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            error_code="VALIDATION_ERROR",
            details=details
        )


class AuthenticationError(AppError):
    """认证错误"""

    def __init__(
        self,
        message: str = "认证失败",
        details: Optional[dict[str, Any]] = None
    ) -> None:
        super().__init__(
            message=message,
            status_code=status.HTTP_401_UNAUTHORIZED,
            error_code="AUTHENTICATION_ERROR",
            details=details
        )


class AuthorizationError(AppError):
    """授权错误"""

    def __init__(
        self,
        message: str = "权限不足",
        details: Optional[dict[str, Any]] = None
    ) -> None:
        super().__init__(
            message=message,
            status_code=status.HTTP_403_FORBIDDEN,
            error_code="AUTHORIZATION_ERROR",
            details=details
        )


class NotFoundError(AppError):
    """资源未找到错误"""

    def __init__(
        self,
        message: str = "资源不存在",
        resource_type: str = "resource",
        resource_id: Optional[str | int] = None,
        details: Optional[dict[str, Any]] = None
    ) -> None:
        full_message = message
        if resource_id is not None:
            full_message = f"{resource_type} {resource_id} 不存在"

        super().__init__(
            message=full_message,
            status_code=status.HTTP_404_NOT_FOUND,
            error_code="NOT_FOUND",
            details=details
        )


class BusinessError(AppError):
    """业务逻辑错误"""

    def __init__(
        self,
        message: str,
        error_code: str = "BUSINESS_ERROR",
        details: Optional[dict[str, Any]] = None
    ) -> None:
        super().__init__(
            message=message,
            status_code=status.HTTP_400_BAD_REQUEST,
            error_code=error_code,
            details=details
        )


class DatabaseError(AppError):
    """数据库错误"""

    def __init__(
        self,
        message: str = "数据库操作失败",
        original_error: Optional[Exception] = None,
        details: Optional[dict[str, Any]] = None
    ) -> None:
        error_details = details or {}
        if original_error:
            error_details["original_error"] = str(original_error)
            logger.error(f"Database error: {original_error}")

        super().__init__(
            message=message,
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            error_code="DATABASE_ERROR",
            details=error_details
        )


class ExternalServiceError(AppError):
    """外部服务错误（如 OpenAI API）"""

    def __init__(
        self,
        message: str = "外部服务调用失败",
        service_name: str = "external_service",
        original_error: Optional[Exception] = None,
        details: Optional[dict[str, Any]] = None
    ) -> None:
        error_details = details or {}
        error_details["service"] = service_name
        if original_error:
            error_details["original_error"] = str(original_error)
            logger.error(f"External service error ({service_name}): {original_error}")

        super().__init__(
            message=message,
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            error_code="EXTERNAL_SERVICE_ERROR",
            details=error_details
        )


def create_error_response(
    message: str,
    error_code: str,
    status_code: int,
    details: Optional[dict[str, Any]] = None
) -> JSONResponse:
    """创建统一的错误响应"""
    response_data: dict[str, Any] = {
        "error": {
            "code": error_code,
            "message": message,
        }
    }

    if details:
        response_data["error"]["details"] = details

    return JSONResponse(
        status_code=status_code,
        content=response_data
    )


async def app_error_handler(request: Request, exc: AppError) -> JSONResponse:
    """处理应用程序自定义异常"""
    logger.warning(f"App error [{exc.error_code}]: {exc.message}")
    return create_error_response(
        message=exc.message,
        error_code=exc.error_code,
        status_code=exc.status_code,
        details=exc.details if exc.details else None
    )


async def http_exception_handler(request: Request, exc: HTTPException) -> JSONResponse:
    """处理 HTTP 异常"""
    logger.warning(f"HTTP error [{exc.status_code}]: {exc.detail}")

    error_code = "HTTP_ERROR"
    if exc.status_code == status.HTTP_401_UNAUTHORIZED:
        error_code = "UNAUTHORIZED"
    elif exc.status_code == status.HTTP_403_FORBIDDEN:
        error_code = "FORBIDDEN"
    elif exc.status_code == status.HTTP_404_NOT_FOUND:
        error_code = "NOT_FOUND"

    return create_error_response(
        message=str(exc.detail),
        error_code=error_code,
        status_code=exc.status_code
    )


async def validation_exception_handler(request: Request, exc: RequestValidationError) -> JSONResponse:
    """处理请求验证异常"""
    errors = []
    for error in exc.errors():
        errors.append({
            "loc": error.get("loc", []),
            "msg": error.get("msg", ""),
            "type": error.get("type", "")
        })

    logger.warning(f"Validation error: {errors}")

    return create_error_response(
        message="请求参数验证失败",
        error_code="VALIDATION_ERROR",
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        details={"errors": errors}
    )


async def sqlalchemy_error_handler(request: Request, exc: SQLAlchemyError) -> JSONResponse:
    """处理 SQLAlchemy 数据库异常"""
    logger.error(f"Database error: {exc}")

    if isinstance(exc, IntegrityError):
        return create_error_response(
            message="数据完整性冲突",
            error_code="DATA_CONFLICT",
            status_code=status.HTTP_409_CONFLICT,
            details={"original_error": str(exc)}
        )
    elif isinstance(exc, OperationalError):
        return create_error_response(
            message="数据库连接失败",
            error_code="DATABASE_UNAVAILABLE",
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE
        )
    else:
        return create_error_response(
            message="数据库操作失败",
            error_code="DATABASE_ERROR",
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


async def general_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    """处理所有未捕获的异常"""
    logger.error(f"Unhandled exception: {exc}", exc_info=True)

    return create_error_response(
        message="服务器内部错误",
        error_code="INTERNAL_ERROR",
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR
    )


def register_exception_handlers(app) -> None:
    """在 FastAPI 应用中注册所有异常处理器"""
    from fastapi import FastAPI
    from fastapi.exceptions import RequestValidationError
    from sqlalchemy.exc import SQLAlchemyError

    if not isinstance(app, FastAPI):
        return

    app.add_exception_handler(AppError, app_error_handler)
    app.add_exception_handler(HTTPException, http_exception_handler)
    app.add_exception_handler(RequestValidationError, validation_exception_handler)
    app.add_exception_handler(SQLAlchemyError, sqlalchemy_error_handler)
    app.add_exception_handler(Exception, general_exception_handler)
