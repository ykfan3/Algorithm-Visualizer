from __future__ import annotations

from typing import Any

from ..database import dumps_json, get_connection


def save_execution_record(
    user_id: int | None,
    algorithm_id: str,
    input_data: Any,
    final_result: str,
    step_count: int,
) -> None:
    with get_connection() as connection:
        connection.execute(
            """
            INSERT INTO execution_records (user_id, algorithm_id, input_json, final_result, step_count)
            VALUES (?, ?, ?, ?, ?)
            """,
            (user_id, algorithm_id, dumps_json(input_data), final_result, step_count),
        )


def save_ai_chat_record(
    user_id: int | None,
    algorithm_id: str | None,
    question: str,
    answer: str,
    current_step: Any,
) -> None:
    with get_connection() as connection:
        connection.execute(
            """
            INSERT INTO ai_chat_records (user_id, algorithm_id, question, answer, current_step_json)
            VALUES (?, ?, ?, ?, ?)
            """,
            (user_id, algorithm_id, question, answer, dumps_json(current_step)),
        )


def list_execution_records(user_id: int, limit: int = 20) -> list[dict[str, Any]]:
    with get_connection() as connection:
        rows = connection.execute(
            """
            SELECT id, algorithm_id AS algorithmId, input_json AS inputJson, final_result AS finalResult,
                   step_count AS stepCount, created_at AS createdAt
            FROM execution_records
            WHERE user_id = ?
            ORDER BY id DESC
            LIMIT ?
            """,
            (user_id, limit),
        ).fetchall()
    return [dict(row) for row in rows]


def list_ai_chat_records(user_id: int, limit: int = 20) -> list[dict[str, Any]]:
    with get_connection() as connection:
        rows = connection.execute(
            """
            SELECT id, algorithm_id AS algorithmId, question, answer, current_step_json AS currentStepJson,
                   created_at AS createdAt
            FROM ai_chat_records
            WHERE user_id = ?
            ORDER BY id DESC
            LIMIT ?
            """,
            (user_id, limit),
        ).fetchall()
    return [dict(row) for row in rows]
