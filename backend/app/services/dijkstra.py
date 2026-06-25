from __future__ import annotations

# Dijkstra 最短路径步骤生成模块。
# 本模块使用网格图方式展示最短路径搜索过程。
# 每个 step 记录当前处理节点、已访问节点、frontier 候选节点、距离表、前驱节点和最终路径。
#
# 图和搜索展示对应李佳新在个人开发日志中的页面与图算法分工，后端 steps 接入由组长统一整合。
# 开发过程中借助 Codex 辅助梳理网格最短路径逻辑，小组人工检查可达、不可达和加权绕路三类场景。

import random
from math import inf
from typing import Any


Cell = tuple[int, int]


def _cell_key(cell: Cell) -> str:
    return f"{cell[0]},{cell[1]}"


def _cell_payload(cell: Cell) -> dict[str, int]:
    return {"row": cell[0], "col": cell[1]}


def _parse_cell(value: Any, label: str) -> Cell:
    if (
        not isinstance(value, list)
        or len(value) != 2
        or isinstance(value[0], bool)
        or isinstance(value[1], bool)
        or not isinstance(value[0], int)
        or not isinstance(value[1], int)
    ):
        raise ValueError(f"{label} 必须是 [row, col] 形式的整数坐标。")
    return value[0], value[1]


def validate_dijkstra_input(input_data: Any) -> dict[str, Any]:
    if not isinstance(input_data, dict):
        raise ValueError("Dijkstra 输入必须是包含 rows、cols、start、end 的对象。")

    rows = input_data.get("rows")
    cols = input_data.get("cols")
    if isinstance(rows, bool) or isinstance(cols, bool) or not isinstance(rows, int) or not isinstance(cols, int):
        raise ValueError("rows 和 cols 必须是整数。")
    if rows < 4 or cols < 4:
        raise ValueError("rows 和 cols 都不能小于 4。")
    if rows > 16 or cols > 28:
        raise ValueError("网格最大不应超过 16 x 28，避免可视化过于拥挤。")

    start = _parse_cell(input_data.get("start"), "start")
    end = _parse_cell(input_data.get("end"), "end")

    def in_bounds(cell: Cell) -> bool:
        return 0 <= cell[0] < rows and 0 <= cell[1] < cols

    if not in_bounds(start):
        raise ValueError("start 坐标超出网格范围。")
    if not in_bounds(end):
        raise ValueError("end 坐标超出网格范围。")
    if start == end:
        raise ValueError("start 和 end 不能是同一个格子。")

    raw_walls = input_data.get("walls", [])
    if not isinstance(raw_walls, list):
        raise ValueError("walls 必须是坐标数组。")

    walls: set[Cell] = set()
    for index, value in enumerate(raw_walls):
        cell = _parse_cell(value, f"walls[{index}]")
        if not in_bounds(cell):
            raise ValueError(f"walls[{index}] 超出网格范围。")
        if cell in {start, end}:
            raise ValueError("墙体不能放在 start 或 end 上。")
        walls.add(cell)

    raw_weights = input_data.get("weights", [])
    if not isinstance(raw_weights, list):
        raise ValueError("weights 必须是数组。")

    weights: dict[Cell, int | float] = {}
    for index, item in enumerate(raw_weights):
        if not isinstance(item, dict):
            raise ValueError(f"weights[{index}] 必须是对象。")
        cell = _parse_cell(item.get("cell"), f"weights[{index}].cell")
        weight = item.get("weight")
        if not in_bounds(cell):
            raise ValueError(f"weights[{index}].cell 超出网格范围。")
        if cell in walls:
            raise ValueError("加权格子不能同时是墙体。")
        if isinstance(weight, bool) or not isinstance(weight, (int, float)) or weight <= 0:
            raise ValueError(f"weights[{index}].weight 必须是正数。")
        weights[cell] = weight

    return {
        "rows": rows,
        "cols": cols,
        "start": start,
        "end": end,
        "walls": walls,
        "weights": weights,
    }


def _neighbors(cell: Cell, rows: int, cols: int, walls: set[Cell]) -> list[Cell]:
    row, col = cell
    candidates = [
        (row - 1, col),
        (row, col + 1),
        (row + 1, col),
        (row, col - 1),
    ]
    return [
        item
        for item in candidates
        if 0 <= item[0] < rows and 0 <= item[1] < cols and item not in walls
    ]


def _format_distance(value: float | int) -> float | int | str:
    return "∞" if value == inf else value


def _build_path(previous: dict[Cell, Cell | None], start: Cell, end: Cell, distance: float) -> list[Cell]:
    if distance == inf:
        return []

    path: list[Cell] = []
    current: Cell | None = end
    while current is not None:
        path.append(current)
        if current == start:
            break
        current = previous[current]

    path.reverse()
    return path if path and path[0] == start else []


def _display_status(status: str) -> str:
    status_map = {
        "initializing": "初始化",
        "selecting": "选择节点",
        "visiting": "访问节点",
        "relaxing": "检查邻居",
        "updated": "距离更新",
        "skipped": "无需更新",
        "done": "完成",
        "unreachable": "不可达",
    }
    return status_map.get(status, status)


def _create_step(
    *,
    step: int,
    step_type: str,
    rows: int,
    cols: int,
    start: Cell,
    end: Cell,
    walls: set[Cell],
    weights: dict[Cell, int | float],
    distances: dict[Cell, float],
    previous: dict[Cell, Cell | None],
    settled: set[Cell],
    current: Cell | None,
    neighbor: Cell | None,
    pseudo_line: int,
    code_line: int,
    description: str,
    status: str,
    path: list[Cell] | None = None,
    result: str = "最短路径搜索中",
    is_finished: bool = False,
) -> dict[str, Any]:
    path_value = path or []
    frontier = [
        cell
        for cell, distance in distances.items()
        if distance < inf and cell not in settled and cell != current
    ]
    distance_map = {
        _cell_key(cell): _format_distance(distance)
        for cell, distance in distances.items()
        if distance < inf or cell in {start, end} or cell == current or cell == neighbor
    }
    previous_map = {
        _cell_key(cell): None if prev is None else _cell_key(prev)
        for cell, prev in previous.items()
        if prev is not None or cell in {start, end} or cell == current or cell == neighbor
    }

    return {
        "step": step,
        "type": step_type,
        "data": {
            "mode": "grid",
            "rows": rows,
            "cols": cols,
            "start": _cell_payload(start),
            "end": _cell_payload(end),
            "walls": [_cell_payload(cell) for cell in sorted(walls)],
            "weights": [
                {"row": cell[0], "col": cell[1], "weight": weight}
                for cell, weight in sorted(weights.items())
            ],
            "currentCell": None if current is None else _cell_payload(current),
            "neighborCell": None if neighbor is None else _cell_payload(neighbor),
            "visited": [_cell_payload(cell) for cell in sorted(settled)],
            "frontier": [_cell_payload(cell) for cell in sorted(frontier)],
            "path": [_cell_payload(cell) for cell in path_value],
            "distanceMap": distance_map,
            "previousMap": previous_map,
            "status": status,
        },
        "active": [_cell_key(cell) for cell in [current, neighbor] if cell is not None],
        "pseudoLine": pseudo_line,
        "codeLine": code_line,
        "variables": {
            "current": "无" if current is None else _cell_key(current),
            "neighbor": "无" if neighbor is None else _cell_key(neighbor),
            "visitedCount": len(settled),
            "frontierCount": len(frontier),
            "endDistance": _format_distance(distances[end]),
            "status": _display_status(status),
        },
        "description": description,
        "isFinished": is_finished,
        "resultStatus": status,
        "result": result,
    }


# 生成 Dijkstra 执行步骤，而不是只返回最短路径。
# 每个 step 记录当前格子、邻居、距离表、前驱表、frontier、visited 和 final path，
# 便于前端同步展示路径搜索过程和代码高亮。
def generate_dijkstra_steps(input_data: Any) -> list[dict[str, Any]]:
    normalized = validate_dijkstra_input(input_data)
    rows: int = normalized["rows"]
    cols: int = normalized["cols"]
    start: Cell = normalized["start"]
    end: Cell = normalized["end"]
    walls: set[Cell] = normalized["walls"]
    weights: dict[Cell, int | float] = normalized["weights"]
    cells = [
        (row, col)
        for row in range(rows)
        for col in range(cols)
        if (row, col) not in walls
    ]
    distances = {cell: inf for cell in cells}
    previous: dict[Cell, Cell | None] = {cell: None for cell in cells}
    settled: set[Cell] = set()
    distances[start] = 0
    steps: list[dict[str, Any]] = []
    step_number = 1

    def push(
        step_type: str,
        current: Cell | None,
        neighbor: Cell | None,
        pseudo_line: int,
        code_line: int,
        description: str,
        status: str,
        path: list[Cell] | None = None,
        result: str = "最短路径搜索中",
        is_finished: bool = False,
    ) -> None:
        nonlocal step_number
        steps.append(
            _create_step(
                step=step_number,
                step_type=step_type,
                rows=rows,
                cols=cols,
                start=start,
                end=end,
                walls=walls,
                weights=weights,
                distances=distances,
                previous=previous,
                settled=settled,
                current=current,
                neighbor=neighbor,
                pseudo_line=pseudo_line,
                code_line=code_line,
                description=description,
                status=status,
                path=path,
                result=result,
                is_finished=is_finished,
            )
        )
        step_number += 1

    push(
        "init",
        None,
        None,
        1,
        2,
        f"初始化网格：起点 {_cell_key(start)} 的距离为 0，其他可通行格子距离为 ∞，墙体不可访问。",
        "initializing",
    )

    while len(settled) < len(cells):
        candidates = [cell for cell in cells if cell not in settled]
        current = min(candidates, key=lambda cell: distances[cell])

        if distances[current] == inf:
            path = _build_path(previous, start, end, distances[end])
            push(
                "unreachable",
                current,
                None,
                7,
                20,
                "剩余未访问格子的距离都是 ∞，终点无法到达。",
                "unreachable",
                path=path,
                result=f"不可达：从 {_cell_key(start)} 到 {_cell_key(end)} 不存在路径。",
                is_finished=True,
            )
            return steps

        push(
            "select-cell",
            current,
            None,
            3,
            8,
            f"从未访问格子中选择距离最小的格子 {_cell_key(current)}，当前距离为 {_format_distance(distances[current])}。",
            "selecting",
        )

        settled.add(current)
        push(
            "visit-cell",
            current,
            None,
            4,
            9,
            f"访问格子 {_cell_key(current)}，它的最短距离已经确定。",
            "visiting",
        )

        if current == end:
            path = _build_path(previous, start, end, distances[end])
            push(
                "target-found",
                current,
                None,
                7,
                20,
                f"终点 {_cell_key(end)} 已经确定，回溯前驱格子得到最短路径。",
                "done",
                path=path,
                result=f"最短路径长度：{_format_distance(distances[end])}，路径节点数：{len(path)}。",
                is_finished=True,
            )
            return steps

        for neighbor in _neighbors(current, rows, cols, walls):
            if neighbor in settled:
                continue

            step_cost = weights.get(neighbor, 1)
            candidate = distances[current] + step_cost
            old_distance = distances[neighbor]
            push(
                "relax-neighbor",
                current,
                neighbor,
                5,
                12,
                f"检查邻居 {_cell_key(neighbor)}：候选距离 = {_format_distance(distances[current])} + {step_cost} = {candidate}。",
                "relaxing",
            )

            # 边松弛是 Dijkstra 算法的核心：如果新距离更短，就更新距离表和前驱节点。
            if candidate < old_distance:
                distances[neighbor] = candidate
                previous[neighbor] = current
                push(
                    "update-neighbor",
                    current,
                    neighbor,
                    6,
                    14,
                    f"候选距离 {candidate} 更短，更新 {_cell_key(neighbor)} 的距离，并记录前驱为 {_cell_key(current)}。",
                    "updated",
                )
            else:
                push(
                    "keep-neighbor",
                    current,
                    neighbor,
                    6,
                    16,
                    f"候选距离 {candidate} 不短于原距离 {_format_distance(old_distance)}，保持 {_cell_key(neighbor)} 不变。",
                    "skipped",
                )

    path = _build_path(previous, start, end, distances[end])
    push(
        "done",
        None,
        None,
        7,
        20,
        "所有可达格子都已处理完成，输出最终路径。",
        "done" if path else "unreachable",
        path=path,
        result=(
            f"最短路径长度：{_format_distance(distances[end])}，路径节点数：{len(path)}。"
            if path
            else f"不可达：从 {_cell_key(start)} 到 {_cell_key(end)} 不存在路径。"
        ),
        is_finished=True,
    )
    return steps


def create_random_dijkstra_input() -> dict[str, Any]:
    cases = [
        {
            "rows": 9,
            "cols": 16,
            "start": [4, 2],
            "end": [4, 13],
            "walls": [[1, 6], [2, 6], [3, 6], [4, 6], [5, 6], [6, 6], [7, 6], [1, 10], [2, 10], [3, 10], [5, 10], [6, 10], [7, 10]],
            "weights": [],
        },
        {
            "rows": 8,
            "cols": 14,
            "start": [1, 1],
            "end": [6, 12],
            "walls": [[0, 5], [1, 5], [2, 5], [3, 5], [4, 5], [4, 6], [4, 7], [4, 8], [2, 10], [3, 10], [4, 10], [5, 10]],
            "weights": [],
        },
    ]
    return random.choice(cases)


def evaluate_dijkstra_test(test: dict[str, Any]) -> dict[str, Any]:
    steps = generate_dijkstra_steps(test["input"])
    final_step = steps[-1]
    actual_distance = final_step["data"]["distanceMap"].get(
        _cell_key(tuple(test["input"]["end"]))
    )
    passed = (
        final_step["resultStatus"] == test.get("expectedStatus")
        and actual_distance == test.get("expectedDistance")
    )
    return {
        "testId": test["id"],
        "title": test["title"],
        "expected": test["expected"],
        "actual": final_step["result"],
        "passed": passed,
        "finalStep": final_step,
    }
