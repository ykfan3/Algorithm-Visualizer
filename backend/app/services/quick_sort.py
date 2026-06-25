from __future__ import annotations

# 快速排序步骤生成模块。
# 本模块将快速排序的分区和递归过程拆解为可回放的 steps。
# 可视化重点不是最终有序数组，而是 pivot 如何选择、左右指针如何移动、元素如何交换，
# 以及一次分区完成后左右区间如何继续递归。
#
# 快速排序由组长结合统一 steps 框架完成接入，小组共同检查 pivot、比较元素、交换状态和递归区间字段。
# 开发过程中借助 Codex 辅助生成分区步骤初稿，最终经过人工联调和测试确认。

import random
from typing import Any


Number = int | float


def _as_number(value: Any, label: str) -> Number:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{label} 必须是数字。")
    return value


def validate_quick_sort_input(input_data: Any) -> dict[str, list[Number]]:
    if not isinstance(input_data, dict):
        raise ValueError("Quick Sort 的输入必须是包含 array 的对象。")

    raw_array = input_data.get("array")
    if not isinstance(raw_array, list):
        raise ValueError("Quick Sort 输入必须包含 array 字段。")
    if not raw_array:
        raise ValueError("array 不能为空。")
    if len(raw_array) > 18:
        raise ValueError("array 长度不应超过 18，避免可视化过于拥挤。")

    return {"array": [_as_number(value, f"array[{index}]") for index, value in enumerate(raw_array)]}


def _display_status(status: str) -> str:
    status_map = {
        "partitioning": "分区中",
        "swapping": "交换中",
        "recursing": "递归中",
        "base": "递归边界",
        "done": "排序完成",
    }
    return status_map.get(status, status)


def _create_step(
    *,
    step: int,
    step_type: str,
    array: list[Number],
    low: int | None,
    high: int | None,
    left: int | None,
    right: int | None,
    pivot_index: int | None,
    pivot_value: Number | None,
    pseudo_line: int,
    code_line: int,
    description: str,
    status: str = "partitioning",
    compare_indices: list[int] | None = None,
    swap_indices: list[int] | None = None,
    sorted_indices: set[int] | None = None,
    recursion_stack: list[list[int]] | None = None,
    result: str = "排序进行中",
    is_finished: bool = False,
) -> dict[str, Any]:
    has_range = low is not None and high is not None and low <= high
    sorted_list = sorted(sorted_indices or set())
    compare_list = compare_indices or []
    swap_list = swap_indices or []
    stack_snapshot = [list(item) for item in (recursion_stack or [])]

    return {
        "step": step,
        "type": step_type,
        "data": {
            "array": list(array),
            "low": low,
            "high": high,
            "range": [low, high] if has_range else [],
            "left": left,
            "right": right,
            "pivotIndex": pivot_index,
            "pivotValue": pivot_value,
            "compareIndices": compare_list,
            "swapIndices": swap_list,
            "sortedIndices": sorted_list,
            "recursionStack": stack_snapshot,
            "status": status,
        },
        "active": swap_list or compare_list,
        "pseudoLine": pseudo_line,
        "codeLine": code_line,
        "variables": {
            "pivot": "无" if pivot_value is None else pivot_value,
            "left": "无" if left is None else left,
            "right": "无" if right is None else right,
            "currentRange": f"{low} 到 {high}" if has_range else "空区间",
            "recursiveRanges": stack_snapshot,
            "status": _display_status(status),
        },
        "description": description,
        "isFinished": is_finished,
        "resultStatus": status,
        "result": result,
    }


# 生成快速排序执行步骤，而不是只返回最终有序数组。
# 每个 step 记录当前分区、pivot、左右指针、比较/交换位置和递归栈，
# 让前端能够展示快速排序的分治过程。
def generate_quick_sort_steps(input_data: Any) -> list[dict[str, Any]]:
    normalized = validate_quick_sort_input(input_data)
    array = list(normalized["array"])
    step_number = 1
    steps: list[dict[str, Any]] = []
    sorted_indices: set[int] = set()
    recursion_stack: list[list[int]] = []

    def push(
        step_type: str,
        low: int | None,
        high: int | None,
        left: int | None,
        right: int | None,
        pivot_index: int | None,
        pivot_value: Number | None,
        pseudo_line: int,
        code_line: int,
        description: str,
        status: str = "partitioning",
        compare_indices: list[int] | None = None,
        swap_indices: list[int] | None = None,
        result: str = "排序进行中",
        is_finished: bool = False,
    ) -> None:
        nonlocal step_number
        steps.append(
            _create_step(
                step=step_number,
                step_type=step_type,
                array=array,
                low=low,
                high=high,
                left=left,
                right=right,
                pivot_index=pivot_index,
                pivot_value=pivot_value,
                pseudo_line=pseudo_line,
                code_line=code_line,
                description=description,
                status=status,
                compare_indices=compare_indices,
                swap_indices=swap_indices,
                sorted_indices=sorted_indices,
                recursion_stack=recursion_stack,
                result=result,
                is_finished=is_finished,
            )
        )
        step_number += 1

    def quick_sort(low: int, high: int) -> None:
        if low > high:
            return

        recursion_stack.append([low, high])
        push(
            "enter-range",
            low,
            high,
            None,
            None,
            None,
            None,
            1,
            2,
            f"开始处理递归区间 [{low}, {high}]。",
            "recursing",
        )

        if low == high:
            sorted_indices.add(low)
            push(
                "base-case",
                low,
                high,
                low,
                high,
                low,
                array[low],
                2,
                3,
                f"区间 [{low}, {high}] 只有一个元素 {array[low]}，天然有序，递归返回。",
                "base",
            )
            recursion_stack.pop()
            return

        # 记录 pivot 选择步骤。前端根据该 step 高亮基准元素，说明后续分区都围绕 pivot 展开。
        pivot_position = low
        pivot_value = array[pivot_position]
        left = low
        right = high
        push(
            "choose-pivot",
            low,
            high,
            left,
            right,
            pivot_position,
            pivot_value,
            3,
            4,
            f"选择当前区间第一个元素 array[{pivot_position}] = {pivot_value} 作为 pivot。",
        )

        while left < right:
            while left < right and array[right] >= pivot_value:
                push(
                    "compare-right",
                    low,
                    high,
                    left,
                    right,
                    pivot_position,
                    pivot_value,
                    5,
                    7,
                    f"从右侧比较 array[{right}] = {array[right]} 与 pivot = {pivot_value}，它大于等于 pivot，right 左移。",
                    compare_indices=[right],
                )
                right -= 1
                push(
                    "move-right",
                    low,
                    high,
                    left,
                    right,
                    pivot_position,
                    pivot_value,
                    5,
                    7,
                    f"right 指针移动到下标 {right}。",
                )

            if left < right:
                push(
                    "right-stop",
                    low,
                    high,
                    left,
                    right,
                    pivot_position,
                    pivot_value,
                    5,
                    7,
                    f"右侧找到 array[{right}] = {array[right]}，它小于 pivot，等待与左侧较大元素交换。",
                    compare_indices=[right],
                )

            while left < right and array[left] <= pivot_value:
                push(
                    "compare-left",
                    low,
                    high,
                    left,
                    right,
                    pivot_position,
                    pivot_value,
                    6,
                    8,
                    f"从左侧比较 array[{left}] = {array[left]} 与 pivot = {pivot_value}，它小于等于 pivot，left 右移。",
                    compare_indices=[left],
                )
                left += 1
                push(
                    "move-left",
                    low,
                    high,
                    left,
                    right,
                    pivot_position,
                    pivot_value,
                    6,
                    8,
                    f"left 指针移动到下标 {left}。",
                )

            if left < right:
                push(
                    "left-stop",
                    low,
                    high,
                    left,
                    right,
                    pivot_position,
                    pivot_value,
                    6,
                    8,
                    f"左侧找到 array[{left}] = {array[left]}，它大于 pivot，可以与右侧较小元素交换。",
                    compare_indices=[left],
                )
                push(
                    # 记录交换步骤。交换前后都保留数组状态，避免用户只能看到最终排序结果。
                    "before-swap",
                    low,
                    high,
                    left,
                    right,
                    pivot_position,
                    pivot_value,
                    7,
                    10,
                    f"交换 array[{left}] = {array[left]} 和 array[{right}] = {array[right]}，让较小值到 pivot 左侧，较大值到 pivot 右侧。",
                    "swapping",
                    swap_indices=[left, right],
                )
                array[left], array[right] = array[right], array[left]
                push(
                    "swap",
                    low,
                    high,
                    left,
                    right,
                    pivot_position,
                    pivot_value,
                    7,
                    11,
                    f"交换完成，当前区间围绕 pivot 的左右两侧更加接近有序分区。",
                    "swapping",
                    swap_indices=[left, right],
                )

        push(
            "before-pivot-swap",
            low,
            high,
            left,
            right,
            pivot_position,
            pivot_value,
            8,
            14,
            f"left 与 right 相遇在下标 {left}，将 pivot 放到最终分区位置。",
            "swapping",
            swap_indices=[pivot_position, left],
        )
        array[pivot_position], array[left] = array[left], array[pivot_position]
        sorted_indices.add(left)
        push(
            "partition-done",
            low,
            high,
            left,
            right,
            left,
            pivot_value,
            8,
            14,
            f"pivot = {pivot_value} 已放到下标 {left}。左侧元素不大于 pivot，右侧元素不小于 pivot。",
        )

        left_low, left_high = low, left - 1
        right_low, right_high = left + 1, high

        if left_low <= left_high:
            push(
                "recurse-left",
                left_low,
                left_high,
                None,
                None,
                None,
                None,
                9,
                17,
                f"递归处理 pivot 左侧区间 [{left_low}, {left_high}]。",
                "recursing",
            )
            quick_sort(left_low, left_high)
        if right_low <= right_high:
            push(
                "recurse-right",
                right_low,
                right_high,
                None,
                None,
                None,
                None,
                10,
                18,
                f"递归处理 pivot 右侧区间 [{right_low}, {right_high}]。",
                "recursing",
            )
            quick_sort(right_low, right_high)

        recursion_stack.pop()

    push(
        "init",
        0,
        len(array) - 1,
        None,
        None,
        None,
        None,
        1,
        1,
        "初始化快速排序，对整个数组启动递归分区。",
        "recursing",
    )
    quick_sort(0, len(array) - 1)
    sorted_indices.update(range(len(array)))
    push(
        "done",
        0,
        len(array) - 1,
        None,
        None,
        None,
        None,
        11,
        20,
        "所有递归区间处理完成，数组已经升序排列。",
        "done",
        result=f"排序完成：{array}",
        is_finished=True,
    )
    return steps


def create_random_quick_sort_input() -> dict[str, Any]:
    length = random.randint(7, 10)
    array = random.sample(range(1, 40), length)
    return {"array": array}


def evaluate_quick_sort_test(test: dict[str, Any]) -> dict[str, Any]:
    steps = generate_quick_sort_steps(test["input"])
    final_step = steps[-1]
    actual_array = final_step["data"].get("array")
    passed = actual_array == test.get("expectedArray")
    return {
        "testId": test["id"],
        "title": test["title"],
        "expected": test["expected"],
        "actual": final_step["result"],
        "passed": passed,
        "finalStep": final_step,
    }
