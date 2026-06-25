from __future__ import annotations

# 交互式学习反馈服务模块。
# 本模块用于保存关键步骤问题的用户答案、正确答案、答题结果和知识点，
# 并根据一次算法执行中的答题情况生成学习报告。
# 该功能由组长于凯帆负责整合，用于将算法演示从“被动观看”扩展为“主动判断和反馈”。

from collections import Counter
from typing import Any

from ..database import get_connection


def save_learning_answer(user_id: int, payload: dict[str, Any]) -> int:
    execution_record_id = payload.get("executionRecordId")
    with get_connection() as connection:
        cursor = connection.execute(
            """
            INSERT INTO learning_records (
              user_id, algorithm_id, execution_record_id, step_index, question_id, question,
              user_answer, correct_answer, is_correct, explanation, knowledge_point
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(user_id, execution_record_id, question_id) DO UPDATE SET
              user_answer = excluded.user_answer,
              correct_answer = excluded.correct_answer,
              is_correct = excluded.is_correct,
              explanation = excluded.explanation,
              knowledge_point = excluded.knowledge_point,
              created_at = CURRENT_TIMESTAMP
            """,
            (
                user_id,
                payload["algorithmId"],
                execution_record_id,
                int(payload["stepIndex"]),
                payload["questionId"],
                payload["question"],
                payload["userAnswer"],
                payload["correctAnswer"],
                1 if payload["isCorrect"] else 0,
                payload["explanation"],
                payload["knowledgePoint"],
            ),
        )
        if cursor.lastrowid:
            return int(cursor.lastrowid)
        row = connection.execute(
            """
            SELECT id FROM learning_records
            WHERE user_id = ? AND execution_record_id IS ? AND question_id = ?
            """,
            (user_id, execution_record_id, payload["questionId"]),
        ).fetchone()
        return int(row["id"]) if row else 0


def list_learning_records(user_id: int, algorithm_id: str | None = None, limit: int = 50) -> list[dict[str, Any]]:
    where = "WHERE user_id = ?"
    params: list[Any] = [user_id]
    if algorithm_id:
        where += " AND algorithm_id = ?"
        params.append(algorithm_id)
    params.append(limit)

    with get_connection() as connection:
        rows = connection.execute(
            f"""
            SELECT id, algorithm_id AS algorithmId, execution_record_id AS executionRecordId,
                   step_index AS stepIndex, question_id AS questionId, question,
                   user_answer AS userAnswer, correct_answer AS correctAnswer,
                   is_correct AS isCorrect, explanation, knowledge_point AS knowledgePoint,
                   created_at AS createdAt
            FROM learning_records
            {where}
            ORDER BY id DESC
            LIMIT ?
            """,
            params,
        ).fetchall()
    return [_normalize_learning_row(dict(row)) for row in rows]


def get_learning_report(user_id: int, execution_record_id: int) -> dict[str, Any]:
    with get_connection() as connection:
        execution = connection.execute(
            """
            SELECT id, algorithm_id AS algorithmId, step_count AS stepCount, created_at AS createdAt
            FROM execution_records
            WHERE id = ? AND user_id = ?
            """,
            (execution_record_id, user_id),
        ).fetchone()
        rows = connection.execute(
            """
            SELECT id, algorithm_id AS algorithmId, execution_record_id AS executionRecordId,
                   step_index AS stepIndex, question_id AS questionId, question,
                   user_answer AS userAnswer, correct_answer AS correctAnswer,
                   is_correct AS isCorrect, explanation, knowledge_point AS knowledgePoint,
                   created_at AS createdAt
            FROM learning_records
            WHERE user_id = ? AND execution_record_id = ?
            ORDER BY step_index ASC, id ASC
            """,
            (user_id, execution_record_id),
        ).fetchall()

    records = [_normalize_learning_row(dict(row)) for row in rows]
    algorithm_id = execution["algorithmId"] if execution else (records[0]["algorithmId"] if records else "unknown")
    total = len(records)
    correct = sum(1 for item in records if item["isCorrect"])
    wrong = total - correct
    accuracy = round((correct / total) * 100, 1) if total else 0.0

    correct_points = Counter(item["knowledgePoint"] for item in records if item["isCorrect"])
    wrong_points = Counter(item["knowledgePoint"] for item in records if not item["isCorrect"])
    strong_points = [point for point, _ in correct_points.most_common(3)]
    weak_points = [point for point, _ in wrong_points.most_common(3)]

    if total == 0:
        summary = "本次执行未产生交互学习记录。"
        suggestions = ["播放算法并回答关键步骤问题后，系统会生成更完整的学习反馈。"]
    elif wrong == 0:
        summary = f"本次学习共完成 {total} 个交互问题，全部回答正确，说明关键步骤理解较稳定。"
        suggestions = ["可以尝试更复杂输入数据，观察算法在边界场景下的执行过程。"]
    else:
        weak_text = "、".join(weak_points) if weak_points else "相关知识点"
        summary = f"本次学习共完成 {total} 个交互问题，正确率为 {accuracy}%。建议重点复习：{weak_text}。"
        suggestions = [f"复习 {point} 的判断依据和变量变化。" for point in weak_points]
        suggestions.append("使用上一步/下一步反复观察答错问题所在的算法状态。")

    return {
        "executionRecordId": execution_record_id,
        "algorithmId": algorithm_id,
        "createdAt": execution["createdAt"] if execution else "",
        "stepCount": execution["stepCount"] if execution else 0,
        "totalQuestions": total,
        "correctCount": correct,
        "wrongCount": wrong,
        "accuracy": accuracy,
        "strongPoints": strong_points,
        "weakPoints": weak_points,
        "summary": summary,
        "suggestions": suggestions,
        "records": records,
    }


def _normalize_learning_row(row: dict[str, Any]) -> dict[str, Any]:
    row["isCorrect"] = bool(row.get("isCorrect"))
    return row
