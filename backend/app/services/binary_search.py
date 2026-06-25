from __future__ import annotations

# 二分查找步骤生成模块。
# 本模块负责将二分查找拆解为一组可视化 steps，而不是只返回最终查找结果。
#
# 每次循环主要记录 left、mid、right 指针、当前查找区间、array[mid] 与 target 的比较结果，
# 以及下一步移动 left 还是 right。前端根据这些字段展示数组块、指针标签和步骤说明。
#
# 该模块对应罗睿智在个人开发日志中的查找算法分工；开发过程中借助 Codex 辅助整理步骤拆解，
# 后续由小组人工核对目标值存在、不存在和边界位置等场景。

import random
from typing import Any


def _as_number(value: Any, label: str) -> int | float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{label} 必须是数字。")
    return value


def validate_binary_input(input_data: Any) -> dict[str, Any]:
    if not isinstance(input_data, dict):
        raise ValueError("Binary Search 的输入必须是包含 array 和 target 的对象。")

    raw_array = input_data.get("array")
    if not isinstance(raw_array, list):
        raise ValueError("Binary Search 输入必须包含 array 字段。")
    if not raw_array:
        raise ValueError("array 不能为空。")
    if len(raw_array) > 24:
        raise ValueError("array 长度不应超过 24，避免可视化过于拥挤。")

    array = [_as_number(value, f"array[{index}]") for index, value in enumerate(raw_array)]
    for index in range(1, len(array)):
        if array[index - 1] > array[index]:
            raise ValueError("Binary Search 要求 array 按升序排列。")

    target = _as_number(input_data.get("target"), "target")
    return {"array": array, "target": target}


def _create_step(
    *,
    step: int,
    step_type: str,
    array: list[int | float],
    target: int | float,
    left: int,
    mid: int | None,
    right: int,
    pseudo_line: int,
    code_line: int,
    description: str,
    status: str,
    result: str = "查找进行中",
    is_finished: bool = False,
    found_index: int | None = None,
) -> dict[str, Any]:
    has_range = left <= right
    compare_value = None if mid is None else array[mid]

    return {
        "step": step,
        "type": step_type,
        "data": {
            "array": list(array),
            "target": target,
            "left": left,
            "mid": mid,
            "right": right,
            "range": [left, right] if has_range else [],
            "compareIndex": mid,
            "compareValue": compare_value,
            "foundIndex": found_index,
            "status": status,
        },
        "active": [] if mid is None else [mid],
        "pseudoLine": pseudo_line,
        "codeLine": code_line,
        "variables": {
            "target": target,
            "left": left,
            "mid": "未计算" if mid is None else mid,
            "right": right,
            "currentValue": "无" if compare_value is None else compare_value,
            "searchRange": f"{left} 到 {right}" if has_range else "空区间",
            "status": _display_status(status),
        },
        "description": description,
        "isFinished": is_finished,
        "resultStatus": status,
        "result": result,
    }


def _display_status(status: str) -> str:
    status_map = {
        "searching": "查找中",
        "found": "查找成功",
        "not-found": "查找失败",
    }
    return status_map.get(status, status)


# 生成二分查找执行步骤，而不是只返回最终结果。
# 每个 step 记录当前数组、指针位置、比较值、伪代码行、源码行和说明文本，
# 便于前端进行播放、单步、回退和可视化联动。
def generate_binary_search_steps(input_data: Any) -> list[dict[str, Any]]:
    normalized = validate_binary_input(input_data)
    array = normalized["array"]
    target = normalized["target"]
    left = 0
    right = len(array) - 1
    step_number = 1
    steps: list[dict[str, Any]] = []

    def push(
        step_type: str,
        mid: int | None,
        pseudo_line: int,
        code_line: int,
        description: str,
        status: str = "searching",
        result: str = "查找进行中",
        is_finished: bool = False,
        found_index: int | None = None,
    ) -> None:
        nonlocal step_number
        steps.append(
            _create_step(
                step=step_number,
                step_type=step_type,
                array=array,
                target=target,
                left=left,
                mid=mid,
                right=right,
                pseudo_line=pseudo_line,
                code_line=code_line,
                description=description,
                status=status,
                result=result,
                is_finished=is_finished,
                found_index=found_index,
            )
        )
        step_number += 1

    push("init", None, 1, 2, "初始化 left = 0，right = array.length - 1，查找区间覆盖整个有序数组。")

    while left <= right:
        # 记录 mid 计算步骤。该步骤用于前端高亮 mid 指针，展示查找区间如何被二分。
        mid = (left + right) // 2
        current = array[mid]
        push("calculate-mid", mid, 3, 5, f"计算 mid = floor(({left} + {right}) / 2) = {mid}。")

        # 根据 array[mid] 与 target 的比较结果生成不同类型的 step，区分找到、向右查找和向左查找。
        if current == target:
            push(
                "found",
                mid,
                4,
                6,
                f"比较 array[{mid}] = {current} 与 target = {target}，二者相等，查找成功。",
                "found",
                f"找到目标值：target {target} 位于下标 {mid}。",
                True,
                mid,
            )
            return steps

        if current < target:
            old_left = left
            left = mid + 1
            push(
                "move-right",
                mid,
                5,
                7,
                f"比较 array[{mid}] = {current} 与 target = {target}。目标值更大，因此舍弃下标 {old_left} 到 {mid}，继续查找右半区。",
            )
        else:
            old_right = right
            right = mid - 1
            push(
                "move-left",
                mid,
                6,
                8,
                f"比较 array[{mid}] = {current} 与 target = {target}。目标值更小，因此舍弃下标 {mid} 到 {old_right}，继续查找左半区。",
            )

    push(
        "not-found",
        None,
        7,
        10,
        f"此时 left = {left} 已经大于 right = {right}，查找区间为空，说明目标值不存在。",
        "not-found",
        f"未找到目标值：target {target} 不在数组中。",
        True,
        -1,
    )
    return steps


def create_random_binary_input() -> dict[str, Any]:
    length = random.randint(7, 11)
    current = random.randint(0, 4)
    array: list[int] = []
    for _ in range(length):
        current += random.randint(1, 4)
        array.append(current)

    if random.random() >= 0.35:
        target = random.choice(array)
    else:
        target = array[-1] + random.randint(1, 4)
    return {"array": array, "target": target}


def evaluate_binary_search_test(test: dict[str, Any]) -> dict[str, Any]:
    steps = generate_binary_search_steps(test["input"])
    final_step = steps[-1]
    actual_index = final_step["data"].get("foundIndex")
    passed = (
        final_step["resultStatus"] == test.get("expectedStatus")
        and actual_index == test.get("expectedIndex")
    )
    return {
        "testId": test["id"],
        "title": test["title"],
        "expected": test["expected"],
        "actual": final_step["result"],
        "passed": passed,
        "finalStep": final_step,
    }
