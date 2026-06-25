from __future__ import annotations

import hashlib
import json
import os
import sqlite3
from pathlib import Path
from typing import Any

DEFAULT_DB_PATH = Path(__file__).resolve().parents[1] / "data" / "algorithm_vision_app.db"


def get_database_path() -> Path:
    url = os.getenv("DATABASE_URL", "").strip()
    if url.startswith("sqlite:///"):
        raw_path = url.replace("sqlite:///", "", 1)
        path = Path(raw_path)
        if not path.is_absolute():
            path = Path.cwd() / path
        return path
    return DEFAULT_DB_PATH


def get_connection() -> sqlite3.Connection:
    db_path = get_database_path()
    db_path.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(db_path)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA journal_mode = MEMORY")
    connection.execute("PRAGMA synchronous = OFF")
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


# SQLite 数据库初始化。
# 本项目使用 SQLite 是因为课程设计场景下数据量较小，部署简单，
# 不需要额外安装数据库服务器。
#
# 数据库主要保存 users、sessions、execution_records、ai_chat_records 和 learning_records。
# 这些表用于支持登录认证、历史记录、AI 问答记录、学习记录和项目测试结果追踪。
def init_db() -> None:
    with get_connection() as connection:
        connection.executescript(
            """
            CREATE TABLE IF NOT EXISTS users (
              id INTEGER PRIMARY KEY AUTOINCREMENT,
              username TEXT NOT NULL UNIQUE,
              password_hash TEXT NOT NULL,
              password_salt TEXT NOT NULL,
              created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS sessions (
              token TEXT PRIMARY KEY,
              user_id INTEGER NOT NULL,
              created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
              expires_at TEXT NOT NULL,
              FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
            );

            CREATE TABLE IF NOT EXISTS execution_records (
              id INTEGER PRIMARY KEY AUTOINCREMENT,
              user_id INTEGER,
              algorithm_id TEXT NOT NULL,
              input_json TEXT NOT NULL,
              final_result TEXT,
              step_count INTEGER NOT NULL,
              created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
              FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE SET NULL
            );

            CREATE TABLE IF NOT EXISTS ai_chat_records (
              id INTEGER PRIMARY KEY AUTOINCREMENT,
              user_id INTEGER,
              algorithm_id TEXT,
              question TEXT NOT NULL,
              answer TEXT NOT NULL,
              current_step_json TEXT,
              created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
              FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE SET NULL
            );

            -- learning_records 表用于保存交互式学习反馈。
            -- 每条记录对应用户在某个算法步骤中的一次答题结果，
            -- 包括题目、用户答案、正确答案、是否正确、解释和知识点。
            CREATE TABLE IF NOT EXISTS learning_records (
              id INTEGER PRIMARY KEY AUTOINCREMENT,
              user_id INTEGER NOT NULL,
              algorithm_id TEXT NOT NULL,
              execution_record_id INTEGER,
              step_index INTEGER NOT NULL,
              question_id TEXT NOT NULL,
              question TEXT NOT NULL,
              user_answer TEXT NOT NULL,
              correct_answer TEXT NOT NULL,
              is_correct INTEGER NOT NULL,
              explanation TEXT NOT NULL,
              knowledge_point TEXT NOT NULL,
              created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
              FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
              FOREIGN KEY (execution_record_id) REFERENCES execution_records(id) ON DELETE SET NULL
            );

            CREATE UNIQUE INDEX IF NOT EXISTS idx_learning_once
            ON learning_records(user_id, execution_record_id, question_id);
            """
        )
        ensure_default_admin(connection)


def ensure_default_admin(connection: sqlite3.Connection) -> None:
    salt = "algorithm-vision-default-admin"
    digest = hashlib.pbkdf2_hmac("sha256", b"123456", salt.encode("utf-8"), 120_000).hex()
    connection.execute(
        """
        INSERT INTO users (username, password_hash, password_salt)
        VALUES (?, ?, ?)
        ON CONFLICT(username) DO UPDATE SET
          password_hash = excluded.password_hash,
          password_salt = excluded.password_salt
        """,
        ("admin", digest, salt),
    )


def dumps_json(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False, separators=(",", ":"))


def row_to_dict(row: sqlite3.Row | None) -> dict[str, Any] | None:
    if row is None:
        return None
    return dict(row)
