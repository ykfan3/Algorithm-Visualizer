from __future__ import annotations

# 冒泡排序步骤生成模块。
# 本模块负责展示相邻元素比较、条件交换、尾部已排序区间形成和提前结束优化过程。
#
# 该模块对应郭昊在个人开发日志中的排序算法分工。冒泡排序虽然算法简单，
# 但非常适合作为教学型过程可视化示例，因此每次比较、交换、轮次结束和提前结束都会生成 step。
# 开发过程中借助 Codex 辅助整理伪代码和测试场景，最终由小组人工验证普通无序、已有序和逆序数组。

import random
from typing import Any


Number = int | float


def _as_number(value: Any, label: str) -> Number:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{label} 必须是数字。")
    return value


def validate_bubble_sort_input(input_data: Any) -> dict[str, list[Number]]:
    if not isinstance(input_data, dict):
        raise ValueError("Bubble Sort 的输入必须是包含 array 的对象。")

    raw_array = input_data.get("array")
    if not isinstance(raw_array, list):
        raise ValueError("Bubble Sort 输入必须包含 array 字段。")
    if not raw_array:
        raise ValueError("array 不能为空。")
    if len(raw_array) > 18:
        raise ValueError("array 长度不应超过 18，避免可视化过于拥挤。")

    return {"array": [_as_number(value, f"array[{index}]") for index, value in enumerate(raw_array)]}


def _display_status(status: str) -> str:
    status_map = {
        "pass": "本轮扫描",
        "comparing": "比较相邻元素",
        "swapping": "交换元素",
        "sorted": "尾部有序",
        "early-stop": "提前结束",
        "done": "排序完成",
    }
    return status_map.get(status, status)


def _create_step(
    *,
    step: int,
    step_type: str,
    array: list[Number],
    pass_index: int | None,
    end_index: int | None,
    compare_left: int | None,
    compare_right: int | None,
    swapped: bool,
    swap_count: int,
    pseudo_line: int,
    code_line: int,
    description: str,
    status: str,
    compare_indices: list[int] | None = None,
    swap_indices: list[int] | None = None,
    sorted_indices: set[int] | None = None,
    result: str = "排序进行中",
    is_finished: bool = False,
) -> dict[str, Any]:
    sorted_list = sorted(sorted_indices or set())
    compare_list = compare_indices or []
    swap_list = swap_indices or []
    has_range = end_index is not None and end_index >= 0

    return {
        "step": step,
        "type": step_type,
        "data": {
            "array": list(array),
            "passIndex": pass_index,
            "endIndex": end_index,
            "range": [0, end_index] if has_range else [],
            "compareLeft": compare_left,
            "compareRight": compare_right,
            "left": compare_left,
            "right": compare_right,
            "compareIndices": compare_list,
            "swapIndices": swap_list,
            "sortedIndices": sorted_list,
            "swapped": swapped,
            "swapCount": swap_count,
            "status": status,
        },
        "active": swap_list or compare_list,
        "pseudoLine": pseudo_line,
        "codeLine": code_line,
        "variables": {
            "pass": "无" if pass_index is None else pass_index + 1,
            "end": "无" if end_index is None else end_index,
            "j": "无" if compare_left is None else compare_left,
            "currentPair": "无" if compare_left is None or compare_right is None else f"{compare_left} 和 {compare_right}",
            "swapped": swapped,
            "swapCount": swap_count,
            "sortedCount": len(sorted_list),
            "status": _display_status(status),
        },
        "description": description,
        "isFinished": is_finished,
        "resultStatus": status,
        "result": result,
    }


# 生成冒泡排序执行步骤，而不是只返回最终有序数组。
# 每个 step 记录比较位置、交换位置、轮次、尾部有序区间和提前结束状态，
# 便于前端解释较大元素如何逐步移动到数组尾部。
def generate_bubble_sort_steps(input_data: Any) -> list[dict[str, Any]]:
    normalized = validate_bubble_sort_input(input_data)
    array = list(normalized["array"])
    steps: list[dict[str, Any]] = []
    sorted_indices: set[int] = set()
    step_number = 1
    swap_count = 0

    def push(
        step_type: str,
        pass_index: int | None,
        end_index: int | None,
        compare_left: int | None,
        compare_right: int | None,
        swapped: bool,
        pseudo_line: int,
        code_line: int,
        description: str,
        status: str,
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
                pass_index=pass_index,
                end_index=end_index,
                compare_left=compare_left,
                compare_right=compare_right,
                swapped=swapped,
                swap_count=swap_count,
                pseudo_line=pseudo_line,
                code_line=code_line,
                description=description,
                status=status,
                compare_indices=compare_indices,
                swap_indices=swap_indices,
                sorted_indices=sorted_indices,
                result=result,
                is_finished=is_finished,
            )
        )
        step_number += 1

    n = len(array)
    push(
        "init",
        None,
        n - 1,
        None,
        None,
        False,
        1,
        1,
        "初始化冒泡排序，从左到右反复比较相邻元素，将较大的元素逐步冒泡到右侧。",
        "pass",
    )

    if n == 1:
        sorted_indices.add(0)
        push(
            "single-done",
            0,
            0,
            None,
            None,
            False,
            9,
            12,
            f"数组只有一个元素 {array[0]}，天然有序。",
            "done",
            result=f"排序完成：{array}",
            is_finished=True,
        )
        return steps

    finished_early = False
    for pass_index, end in enumerate(range(n - 1, 0, -1)):
        swapped_this_pass = False
        push(
            "start-pass",
            pass_index,
            end,
            None,
            None,
            swapped_this_pass,
            2,
            2,
            f"开始第 {pass_index + 1} 轮扫描，本轮只需要比较下标 0 到 {end} 的未排序区间。",
            "pass",
        )

        for j in range(end):
            left_value = array[j]
            right_value = array[j + 1]
            push(
                "compare",
                pass_index,
                end,
                j,
                j + 1,
                swapped_this_pass,
                5,
                5,
                f"比较相邻元素 array[{j}] = {left_value} 和 array[{j + 1}] = {right_value}。",
                "comparing",
                compare_indices=[j, j + 1],
            )

            if array[j] > array[j + 1]:
                push(
                    "before-swap",
                    pass_index,
                    end,
                    j,
                    j + 1,
                    swapped_this_pass,
                    6,
                    6,
                    f"因为 {array[j]} > {array[j + 1]}，二者顺序错误，需要交换。",
                    "swapping",
                    swap_indices=[j, j + 1],
                )
                array[j], array[j + 1] = array[j + 1], array[j]
                swapped_this_pass = True
                swap_count += 1
                push(
                    "swap",
                    pass_index,
                    end,
                    j,
                    j + 1,
                    swapped_this_pass,
                    6,
                    7,
                    f"交换完成，较大的元素向右移动一格，当前数组变为 {array}。",
                    "swapping",
                    swap_indices=[j, j + 1],
                )
            else:
                push(
                    "keep-order",
                    pass_index,
                    end,
                    j,
                    j + 1,
                    swapped_this_pass,
                    5,
                    5,
                    f"因为 {array[j]} <= {array[j + 1]}，这两个相邻元素顺序正确，不需要交换。",
                    "comparing",
                    compare_indices=[j, j + 1],
                )

        sorted_indices.add(end)
        push(
            "end-pass",
            pass_index,
            end,
            None,
            None,
            swapped_this_pass,
            7,
            9,
            f"第 {pass_index + 1} 轮结束，本轮最大值已经冒泡到下标 {end}，该位置确定有序。",
            "sorted",
        )

        # 如果本轮没有发生交换，说明数组已有序，可提前结束，这是冒泡排序优化的重点场景。
        if not swapped_this_pass:
            sorted_indices.update(range(0, end + 1))
            push(
                "early-stop",
                pass_index,
                end,
                None,
                None,
                swapped_this_pass,
                8,
                10,
                "本轮没有发生任何交换，说明剩余未排序区间已经有序，可以提前结束。",
                "early-stop",
            )
            finished_early = True
            break

    sorted_indices.update(range(n))
    finish_description = "所有轮次完成，数组已经升序排列。"
    if finished_early:
        finish_description = "冒泡排序提前结束，数组已经升序排列。"
    push(
        "done",
        None,
        n - 1,
        None,
        None,
        False,
        9,
        12,
        finish_description,
        "done",
        result=f"排序完成：{array}",
        is_finished=True,
    )
    return steps


def create_random_bubble_sort_input() -> dict[str, Any]:
    length = random.randint(7, 10)
    array = [random.randint(1, 40) for _ in range(length)]
    return {"array": array}


def evaluate_bubble_sort_test(test: dict[str, Any]) -> dict[str, Any]:
    steps = generate_bubble_sort_steps(test["input"])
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
