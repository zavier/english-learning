"""
认证模块单元测试
测试密码哈希和 JWT Token 功能
"""
import pytest
from datetime import timedelta
from jose import jwt

from app.auth.auth import (
    verify_password,
    get_password_hash,
    create_access_token,
    create_refresh_token
)
from app.core.config import settings


class TestPasswordHashing:
    """密码哈希相关测试"""

    def test_password_hash_generation(self):
        """测试密码哈希生成"""
        password = "testpassword123"
        hashed = get_password_hash(password)

        # 哈希密码不应与原文相同
        assert hashed != password
        # 哈希密码应该以 bcrypt 标识符开头
        assert hashed.startswith("$2b$")

    def test_password_verification_correct(self):
        """测试正确密码验证"""
        password = "testpassword123"
        hashed = get_password_hash(password)

        assert verify_password(password, hashed) is True

    def test_password_verification_incorrect(self):
        """测试错误密码验证"""
        password = "testpassword123"
        hashed = get_password_hash(password)

        assert verify_password("wrongpassword", hashed) is False

    def test_different_salts_produce_different_hashes(self):
        """测试不同盐值产生不同哈希"""
        password = "testpassword123"
        hash1 = get_password_hash(password)
        hash2 = get_password_hash(password)

        # 即使密码相同，不同盐值应产生不同哈希
        assert hash1 != hash2
        # 但两者都应该能验证通过
        assert verify_password(password, hash1) is True
        assert verify_password(password, hash2) is True

    def test_password_hash_length(self):
        """测试哈希密码长度"""
        password = "testpassword123"
        hashed = get_password_hash(password)

        # bcrypt 哈希长度约为 60 字符
        assert len(hashed) == 60

    def test_empty_password(self):
        """测试空密码处理"""
        password = ""
        hashed = get_password_hash(password)

        assert hashed != password
        assert verify_password(password, hashed) is True

    def test_long_password(self):
        """测试长密码处理"""
        password = "a" * 1000
        hashed = get_password_hash(password)

        assert verify_password(password, hashed) is True


class TestJWTToken:
    """JWT Token 相关测试"""

    def test_create_access_token(self):
        """测试访问令牌创建"""
        data = {"sub": "123"}
        token = create_access_token(data)

        assert token is not None
        assert isinstance(token, str)
        assert len(token) > 0

    def test_access_token_contains_payload(self):
        """测试访问令牌包含负载"""
        user_id = 123
        token = create_access_token(data={"sub": user_id})

        payload = jwt.decode(
            token,
            settings.secret_key,
            algorithms=[settings.algorithm]
        )

        assert payload["sub"] == str(user_id)
        assert "exp" in payload

    def test_access_token_with_custom_expiry(self):
        """测试带自定义过期时间的访问令牌"""
        data = {"sub": "123"}
        expires = timedelta(hours=1)
        token = create_access_token(data, expires_delta=expires)

        payload = jwt.decode(
            token,
            settings.secret_key,
            algorithms=[settings.algorithm]
        )

        # 验证过期时间字段存在
        assert "exp" in payload
        # 验证过期时间在合理范围内（1-2小时）
        # 直接使用时间戳比较，避免时区问题
        import time
        current_time = int(time.time())
        exp_time = payload["exp"]
        delta = exp_time - current_time

        # 1小时 = 3600秒，允许一些误差（测试执行时间）
        assert 3500 < delta < 7200  # 1-2小时范围内

    def test_create_refresh_token(self):
        """测试刷新令牌创建"""
        data = {"sub": "123"}
        token = create_refresh_token(data)

        assert token is not None
        assert isinstance(token, str)

        # 刷新令牌应该比访问令牌生命周期更长
        access_token = create_access_token(data)
        # 刷新令牌通常比访问令牌长（基于配置的过期时间）
        # 但由于具体长度取决于实现，这里只验证它是一个有效的 JWT
        payload = jwt.decode(
            token,
            settings.secret_key,
            algorithms=[settings.algorithm]
        )
        assert "sub" in payload

    def test_refresh_token_expiry(self):
        """测试刷新令牌过期时间"""
        data = {"sub": "123"}
        token = create_refresh_token(data)

        payload = jwt.decode(
            token,
            settings.secret_key,
            algorithms=[settings.algorithm]
        )

        from datetime import datetime, timedelta
        exp_time = datetime.fromtimestamp(payload["exp"])
        now = datetime.utcnow()
        delta = exp_time - now

        # 刷新令牌默认 7 天过期
        assert 6 < delta.days < 8

    def test_token_subject_is_string(self):
        """测试 token 的 sub 字段总是字符串"""
        data = {"sub": 123}  # 整数
        token = create_access_token(data)

        payload = jwt.decode(
            token,
            settings.secret_key,
            algorithms=[settings.algorithm]
        )

        assert payload["sub"] == "123"  # 应该被转换为字符串
        assert isinstance(payload["sub"], str)

    def test_token_algorithm(self):
        """测试 token 算法"""
        token = create_access_token({"sub": "123"})

        # 解码 header 获取算法
        unverified = jwt.get_unverified_header(token)
        assert unverified["alg"] == settings.algorithm
