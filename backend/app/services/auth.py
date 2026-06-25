from __future__ import annotations

# 认证服务模块。
# 负责用户注册、密码哈希校验、session token 创建和当前用户识别。
# 登录用户用于隔离执行记录、AI 问答记录和学习反馈记录。
import hashlib
import hmac
import secrets
from datetime import datetime, timedelta, timezone
from typing import Any

from fastapi import Request

from ..database import get_connection, row_to_dict

SESSION_DAYS = 7


def hash_password(password: str, salt: str | None = None) -> tuple[str, str]:
    actual_salt = salt or secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), actual_salt.encode("utf-8"), 120_000)
    return digest.hex(), actual_salt


def verify_password(password: str, password_hash: str, salt: str) -> bool:
    candidate, _ = hash_password(password, salt)
    return hmac.compare_digest(candidate, password_hash)


def public_user(row: dict[str, Any] | None) -> dict[str, Any] | None:
    if not row:
        return None
    return {
        "id": row["id"],
        "username": row["username"],
        "createdAt": row["created_at"],
    }


def create_user(username: str, password: str) -> dict[str, Any]:
    clean_username = username.strip()
    if len(clean_username) < 3:
        raise ValueError("用户名至少需要 3 个字符。")
    if len(password) < 6:
        raise ValueError("密码至少需要 6 个字符。")

    password_hash, salt = hash_password(password)
    try:
        with get_connection() as connection:
            cursor = connection.execute(
                "INSERT INTO users (username, password_hash, password_salt) VALUES (?, ?, ?)",
                (clean_username, password_hash, salt),
            )
            row = connection.execute("SELECT id, username, created_at FROM users WHERE id = ?", (cursor.lastrowid,)).fetchone()
    except Exception as exc:
        if "UNIQUE" in str(exc).upper():
            raise ValueError("用户名已存在。") from exc
        raise

    user = public_user(row_to_dict(row))
    if user is None:
        raise ValueError("用户创建失败。")
    return user


def authenticate_user(username: str, password: str) -> dict[str, Any]:
    with get_connection() as connection:
        row = connection.execute(
            "SELECT id, username, password_hash, password_salt, created_at FROM users WHERE username = ?",
            (username.strip(),),
        ).fetchone()

    data = row_to_dict(row)
    if not data or not verify_password(password, data["password_hash"], data["password_salt"]):
        raise ValueError("用户名或密码错误。")

    user = public_user(data)
    if user is None:
        raise ValueError("登录失败。")
    return user


def create_session(user_id: int) -> str:
    token = secrets.token_urlsafe(32)
    expires_at = datetime.now(timezone.utc) + timedelta(days=SESSION_DAYS)
    with get_connection() as connection:
        connection.execute(
            "INSERT INTO sessions (token, user_id, expires_at) VALUES (?, ?, ?)",
            (token, user_id, expires_at.isoformat()),
        )
    return token


def delete_session(token: str) -> None:
    with get_connection() as connection:
        connection.execute("DELETE FROM sessions WHERE token = ?", (token,))


def get_user_by_token(token: str | None) -> dict[str, Any] | None:
    if not token:
        return None
    now = datetime.now(timezone.utc).isoformat()
    with get_connection() as connection:
        row = connection.execute(
            """
            SELECT users.id, users.username, users.created_at
            FROM sessions
            JOIN users ON users.id = sessions.user_id
            WHERE sessions.token = ? AND sessions.expires_at > ?
            """,
            (token, now),
        ).fetchone()
    return public_user(row_to_dict(row))


def get_bearer_token(request: Request) -> str | None:
    authorization = request.headers.get("authorization", "")
    prefix = "Bearer "
    if not authorization.startswith(prefix):
        return None
    return authorization[len(prefix) :].strip() or None


def get_user_from_request(request: Request) -> dict[str, Any] | None:
    return get_user_by_token(get_bearer_token(request))
