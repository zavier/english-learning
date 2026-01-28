"""
认证 API 集成测试
测试用户注册、登录、Token 刷新等功能
"""
import pytest
import pytest_asyncio
from httpx import AsyncClient

from app.models.user import User
from app.auth.auth import get_password_hash


class TestUserRegistration:
    """用户注册测试"""

    @pytest.mark.asyncio
    async def test_register_success(self, client):
        """测试成功注册"""
        response = await client.post(
            "/api/auth/register",
            json={
                "email": "newuser@example.com",
                "password": "password123",
                "confirm_password": "password123"
            }
        )

        assert response.status_code == 200
        data = response.json()
        assert data["message"] == "注册成功"
        assert "user_id" in data

    @pytest.mark.asyncio
    async def test_register_password_mismatch(self, client):
        """测试密码不匹配"""
        response = await client.post(
            "/api/auth/register",
            json={
                "email": "newuser@example.com",
                "password": "password123",
                "confirm_password": "differentpassword"
            }
        )

        assert response.status_code == 400
        assert "密码不一致" in response.json()["detail"]

    @pytest.mark.asyncio
    async def test_register_duplicate_email(self, client, test_user):
        """测试重复邮箱注册"""
        response = await client.post(
            "/api/auth/register",
            json={
                "email": "test@example.com",
                "password": "password123",
                "confirm_password": "password123"
            }
        )

        assert response.status_code == 400
        assert "已被注册" in response.json()["detail"]

    @pytest.mark.asyncio
    async def test_register_invalid_email(self, client):
        """测试无效邮箱格式"""
        response = await client.post(
            "/api/auth/register",
            json={
                "email": "invalid-email",
                "password": "password123",
                "confirm_password": "password123"
            }
        )

        # Pydantic 验证应该失败
        assert response.status_code == 422

    @pytest.mark.asyncio
    async def test_register_empty_password(self, client):
        """测试空密码"""
        response = await client.post(
            "/api/auth/register",
            json={
                "email": "newuser@example.com",
                "password": "",
                "confirm_password": ""
            }
        )

        assert response.status_code == 422


class TestUserLogin:
    """用户登录测试"""

    @pytest.mark.asyncio
    async def test_login_success(self, client, test_user):
        """测试成功登录"""
        response = await client.post(
            "/api/auth/login",
            json={
                "email": "test@example.com",
                "password": "testpassword123"
            }
        )

        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert "refresh_token" in data
        assert data["token_type"] == "bearer"

    @pytest.mark.asyncio
    async def test_login_wrong_password(self, client, test_user):
        """测试密码错误"""
        response = await client.post(
            "/api/auth/login",
            json={
                "email": "test@example.com",
                "password": "wrongpassword"
            }
        )

        assert response.status_code == 401
        assert "邮箱或密码错误" in response.json()["detail"]

    @pytest.mark.asyncio
    async def test_login_nonexistent_user(self, client):
        """测试用户不存在"""
        response = await client.post(
            "/api/auth/login",
            json={
                "email": "nonexistent@example.com",
                "password": "password123"
            }
        )

        assert response.status_code == 401
        assert "邮箱或密码错误" in response.json()["detail"]

    @pytest.mark.asyncio
    async def test_login_inactive_user(self, client, db_session):
        """测试账户被禁用"""
        user = User(
            email="inactive@example.com",
            hashed_password=get_password_hash("password123"),
            is_active=False
        )
        db_session.add(user)
        await db_session.commit()

        response = await client.post(
            "/api/auth/login",
            json={
                "email": "inactive@example.com",
                "password": "password123"
            }
        )

        assert response.status_code == 403
        assert "已被禁用" in response.json()["detail"]


class TestTokenRefresh:
    """Token 刷新测试"""

    @pytest.mark.asyncio
    async def test_refresh_token_success(self, client, test_user, auth_headers):
        """测试成功刷新 Token"""
        # 先登录获取刷新令牌
        login_response = await client.post(
            "/api/auth/login",
            json={
                "email": "test@example.com",
                "password": "testpassword123"
            }
        )
        refresh_token = login_response.json()["refresh_token"]

        response = await client.post(
            "/api/auth/refresh",
            json={"refresh_token": refresh_token}
        )

        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert "refresh_token" in data

    @pytest.mark.asyncio
    async def test_refresh_token_invalid(self, client):
        """测试无效刷新令牌"""
        response = await client.post(
            "/api/auth/refresh",
            json={"refresh_token": "invalid-token"}
        )

        assert response.status_code == 401


class TestUserProfile:
    """用户资料测试"""

    @pytest.mark.asyncio
    async def test_get_profile_authenticated(self, client, test_user, auth_headers):
        """测试获取已登录用户资料"""
        response = await client.get(
            "/api/auth/profile",
            headers=auth_headers
        )

        assert response.status_code == 200
        data = response.json()
        assert data["email"] == "test@example.com"
        assert data["nickname"] == "TestUser"

    @pytest.mark.asyncio
    async def test_get_profile_unauthenticated(self, client):
        """测试未登录获取资料"""
        response = await client.get("/api/auth/profile")

        assert response.status_code == 401

    @pytest.mark.asyncio
    async def test_get_profile_invalid_token(self, client):
        """测试无效 Token 获取资料"""
        response = await client.get(
            "/api/auth/profile",
            headers={"Authorization": "Bearer invalid-token"}
        )

        assert response.status_code == 401


class TestUserLogout:
    """用户登出测试"""

    @pytest.mark.asyncio
    async def test_logout_success(self, client, test_user, auth_headers):
        """测试成功登出"""
        response = await client.post(
            "/api/auth/logout",
            headers=auth_headers
        )

        assert response.status_code == 200
        data = response.json()
        assert data["message"] == "退出成功"

    @pytest.mark.asyncio
    async def test_logout_without_auth(self, client):
        """测试未登录登出"""
        response = await client.post("/api/auth/logout")

        assert response.status_code == 401


class TestProfileUpdate:
    """资料更新测试"""

    @pytest.mark.asyncio
    async def test_update_profile_success(self, client, test_user, auth_headers):
        """测试成功更新资料"""
        response = await client.put(
            "/api/auth/profile",
            headers=auth_headers,
            json={"nickname": "UpdatedName"}
        )

        assert response.status_code == 200
        assert response.json()["message"] == "更新成功"

    @pytest.mark.asyncio
    async def test_update_profile_unauthorized(self, client):
        """测试未授权更新资料"""
        response = await client.put(
            "/api/auth/profile",
            json={"nickname": "UpdatedName"}
        )

        assert response.status_code == 401


class TestPasswordChange:
    """密码修改测试"""

    @pytest.mark.asyncio
    async def test_change_password_success(self, client, test_user, auth_headers):
        """测试成功修改密码"""
        response = await client.post(
            "/api/auth/change-password",
            headers=auth_headers,
            json={
                "current_password": "testpassword123",
                "new_password": "newpassword456",
                "confirm_password": "newpassword456"
            }
        )

        assert response.status_code == 200
        assert response.json()["message"] == "密码修改成功"

    @pytest.mark.asyncio
    async def test_change_password_wrong_current(self, client, test_user, auth_headers):
        """测试当前密码错误"""
        response = await client.post(
            "/api/auth/change-password",
            headers=auth_headers,
            json={
                "current_password": "wrongpassword",
                "new_password": "newpassword456",
                "confirm_password": "newpassword456"
            }
        )

        assert response.status_code == 400
        assert "当前密码错误" in response.json()["detail"]

    @pytest.mark.asyncio
    async def test_change_password_mismatch(self, client, test_user, auth_headers):
        """测试新密码不匹配"""
        response = await client.post(
            "/api/auth/change-password",
            headers=auth_headers,
            json={
                "current_password": "testpassword123",
                "new_password": "newpassword456",
                "confirm_password": "differentpassword"
            }
        )

        assert response.status_code == 400
        assert "密码不一致" in response.json()["detail"]
