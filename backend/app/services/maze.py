from __future__ import annotations

# 迷宫求解步骤生成模块。
# 本模块支持 DFS 和 BFS 两种搜索策略，用于展示网格搜索、访问、回退和路径生成过程。
#
# 迷宫状态包括 Empty、Wall、Start、Target、Current、Visited、Frontier、Dead End 和 Final Path。
# 图/搜索展示对应李佳新负责的页面与 DFS/BFS 过程整理，组长负责后端接入和最终联调。
# 开发过程中借助 Codex 辅助整理 DFS/BFS 搜索步骤，小组人工调整状态字段，避免最终路径与普通 visited 混淆。

import random
from collections import deque
from typing import Any


Cell = tuple[int, int]
Grid = list[list[int]]


DEFAULT_MAZE_INPUT: dict[str, Any] = {
    "rows": 10,
    "cols": 16,
    "start": [1, 1],
    "target": [8, 14],
    "strategy": "dfs",
    "grid": [
        [1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1],
        [1, 0, 0, 0, 1, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1],
        [1, 0, 1, 1, 1, 0, 1, 1, 1, 0, 1, 0, 1, 1, 0, 1],
        [1, 0, 1, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 1],
        [1, 0, 1, 1, 1, 1, 1, 0, 1, 1, 1, 1, 0, 1, 0, 1],
        [1, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 1],
        [1, 1, 1, 1, 1, 0, 1, 1, 1, 1, 0, 1, 1, 1, 0, 1],
        [1, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 1, 0, 1],
        [1, 0, 1, 0, 0, 0, 1, 1, 0, 0, 0, 1, 0, 0, 0, 1],
        [1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1],
    ],
}


def _cell_key(cell: Cell) -> str:
    return f"{cell[0]},{cell[1]}"


def _cell_payload(cell: Cell) -> dict[str, int]:
    return {"row": cell[0], "col": cell[1]}


def _parse_cell(value: Any, label: str) -> Cell:
    if isinstance(value, dict):
        value = [value.get("row"), value.get("col")]
    if (
        not isinstance(value, list)
        or len(value) != 2
        or isinstance(value[0], bool)
        or isinstance(value[1], bool)
        or not isinstance(value[0], int)
        or not isinstance(value[1], int)
    ):
        raise ValueError(f"{label} 必须是 [row, col] 或 {{row, col}} 形式的整数坐标。")
    return value[0], value[1]


def _validate_grid(raw_grid: Any) -> Grid:
    if not isinstance(raw_grid, list) or not raw_grid:
        raise ValueError("grid 必须是非空二维数组。")
    if not all(isinstance(row, list) and row for row in raw_grid):
        raise ValueError("grid 的每一行都必须是非空数组。")

    cols = len(raw_grid[0])
    grid: Grid = []
    for row_index, row in enumerate(raw_grid):
        if len(row) != cols:
            raise ValueError("grid 必须是规则矩形，所有行长度必须一致。")
        normalized_row: list[int] = []
        for col_index, value in enumerate(row):
            if isinstance(value, bool) or value not in (0, 1):
                raise ValueError(f"grid[{row_index}][{col_index}] 只能是 0 或 1。")
            normalized_row.append(int(value))
        grid.append(normalized_row)
    return grid


def _grid_from_walls(rows: int, cols: int, walls: set[Cell]) -> Grid:
    return [
        [1 if (row, col) in walls else 0 for col in range(cols)]
        for row in range(rows)
    ]


def _walls_from_grid(grid: Grid) -> set[Cell]:
    return {
        (row, col)
        for row, values in enumerate(grid)
        for col, value in enumerate(values)
        if value == 1
    }


def _parse_walls(input_data: dict[str, Any], rows: int, cols: int, start: Cell, target: Cell) -> set[Cell]:
    raw_walls = input_data.get("walls", [])
    if not isinstance(raw_walls, list):
        raise ValueError("walls 必须是坐标数组。")

    walls: set[Cell] = set()
    for index, value in enumerate(raw_walls):
        cell = _parse_cell(value, f"walls[{index}]")
        if not (0 <= cell[0] < rows and 0 <= cell[1] < cols):
            raise ValueError(f"walls[{index}] 超出迷宫范围。")
        if cell in {start, target}:
            raise ValueError("墙体不能放在 start 或 target 上。")
        walls.add(cell)
    return walls


def validate_maze_input(input_data: Any) -> dict[str, Any]:
    if not isinstance(input_data, dict):
        raise ValueError("Maze Solver 输入必须是对象。")

    raw_grid = input_data.get("grid")
    start = _parse_cell(input_data.get("start"), "start")
    target = _parse_cell(input_data.get("target", input_data.get("end")), "target")

    if raw_grid is not None:
        grid = _validate_grid(raw_grid)
        rows = len(grid)
        cols = len(grid[0])
    else:
        rows = input_data.get("rows")
        cols = input_data.get("cols")
        if isinstance(rows, bool) or isinstance(cols, bool) or not isinstance(rows, int) or not isinstance(cols, int):
            raise ValueError("没有提供 grid 时，rows 和 cols 必须是整数。")
        walls = _parse_walls(input_data, rows, cols, start, target)
        grid = _grid_from_walls(rows, cols, walls)

    if rows < 4 or cols < 4:
        raise ValueError("rows 和 cols 都不能小于 4。")
    if rows > 16 or cols > 28:
        raise ValueError("迷宫最大不应超过 16 x 28，避免可视化过于拥挤。")

    def in_bounds(cell: Cell) -> bool:
        return 0 <= cell[0] < rows and 0 <= cell[1] < cols

    if not in_bounds(start):
        raise ValueError("start 坐标超出迷宫范围。")
    if not in_bounds(target):
        raise ValueError("target 坐标超出迷宫范围。")
    if start == target:
        raise ValueError("start 和 target 不能是同一个格子。")
    if grid[start[0]][start[1]] == 1:
        raise ValueError("start 所在位置必须是可通行区域 0。")
    if grid[target[0]][target[1]] == 1:
        raise ValueError("target 所在位置必须是可通行区域 0。")

    walls = _walls_from_grid(grid)
    strategy = str(input_data.get("strategy", "dfs")).lower()
    if strategy not in {"dfs", "bfs"}:
        raise ValueError("strategy 只能是 dfs 或 bfs。")

    return {
        "rows": rows,
        "cols": cols,
        "grid": grid,
        "start": start,
        "target": target,
        "walls": walls,
        "strategy": strategy,
    }


def _neighbors(cell: Cell, grid: Grid) -> list[Cell]:
    rows = len(grid)
    cols = len(grid[0])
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
        if 0 <= item[0] < rows and 0 <= item[1] < cols and grid[item[0]][item[1]] == 0
    ]


def _build_path(previous: dict[Cell, Cell | None], start: Cell, target: Cell) -> list[Cell]:
    if target not in previous:
        return []

    path: list[Cell] = []
    current: Cell | None = target
    while current is not None:
        path.append(current)
        if current == start:
            break
        current = previous.get(current)

    path.reverse()
    return path if path and path[0] == start else []


def _display_strategy(strategy: str) -> str:
    return "DFS" if strategy == "dfs" else "BFS"


def _display_status(status: str) -> str:
    status_map = {
        "initializing": "初始化",
        "visit": "访问",
        "move": "移动",
        "skip": "跳过",
        "queued": "加入队列",
        "backtrack": "回溯",
        "found": "找到路径",
        "fail": "无解",
    }
    return status_map.get(status, status)


def _create_step(
    *,
    step: int,
    step_type: str,
    grid: Grid,
    start: Cell,
    target: Cell,
    strategy: str,
    visited: set[Cell],
    frontier: list[Cell],
    current: Cell | None,
    next_cell: Cell | None,
    path: list[Cell],
    dead_ends: set[Cell],
    pseudo_line: int,
    code_line: int,
    description: str,
    status: str,
    result: str = "迷宫搜索进行中",
    is_finished: bool = False,
) -> dict[str, Any]:
    rows = len(grid)
    cols = len(grid[0])
    walls = _walls_from_grid(grid)
    return {
        "step": step,
        "type": step_type,
        "data": {
            "mode": "maze",
            "rows": rows,
            "cols": cols,
            "grid": [list(row) for row in grid],
            "start": _cell_payload(start),
            "target": _cell_payload(target),
            "end": _cell_payload(target),
            "walls": [_cell_payload(cell) for cell in sorted(walls)],
            "strategy": strategy,
            "currentCell": None if current is None else _cell_payload(current),
            "nextCell": None if next_cell is None else _cell_payload(next_cell),
            "visited": [_cell_payload(cell) for cell in sorted(visited)],
            "frontier": [_cell_payload(cell) for cell in frontier],
            "path": [_cell_payload(cell) for cell in path],
            "deadEnds": [_cell_payload(cell) for cell in sorted(dead_ends)],
            "status": status,
        },
        "active": [_cell_key(cell) for cell in [current, next_cell] if cell is not None],
        "pseudoLine": pseudo_line,
        "codeLine": code_line,
        "variables": {
            "strategy": _display_strategy(strategy),
            "current": "无" if current is None else _cell_key(current),
            "next": "无" if next_cell is None else _cell_key(next_cell),
            "visitedCount": len(visited),
            "frontierCount": len(frontier),
            "pathLength": len(path),
            "deadEndCount": len(dead_ends),
            "status": _display_status(status),
        },
        "description": description,
        "isFinished": is_finished,
        "resultStatus": status,
        "result": result,
    }


# 生成迷宫搜索执行步骤，而不是只返回最终路径。
# 每个 step 分离记录 visited、frontier、deadEnds 和 path，确保最终路径不会和普通访问区域混淆。
def generate_maze_steps(input_data: Any) -> list[dict[str, Any]]:
    normalized = validate_maze_input(input_data)
    grid: Grid = normalized["grid"]
    start: Cell = normalized["start"]
    target: Cell = normalized["target"]
    strategy: str = normalized["strategy"]

    if strategy == "bfs":
        return _generate_bfs_steps(grid, start, target, strategy)
    return _generate_dfs_steps(grid, start, target, strategy)


def _generate_dfs_steps(grid: Grid, start: Cell, target: Cell, strategy: str) -> list[dict[str, Any]]:
    visited: set[Cell] = set()
    dead_ends: set[Cell] = set()
    trial_path: list[Cell] = []
    final_path: list[Cell] = []
    steps: list[dict[str, Any]] = []
    step_number = 1

    def push(
        step_type: str,
        current: Cell | None,
        next_cell: Cell | None,
        pseudo_line: int,
        code_line: int,
        description: str,
        status: str,
        path_override: list[Cell] | None = None,
        result: str = "迷宫搜索进行中",
        is_finished: bool = False,
    ) -> None:
        nonlocal step_number
        path = path_override if path_override is not None else trial_path
        frontier = [trial_path[-1]] if trial_path else []
        steps.append(
            _create_step(
                step=step_number,
                step_type=step_type,
                grid=grid,
                start=start,
                target=target,
                strategy=strategy,
                visited=visited,
                frontier=frontier,
                current=current,
                next_cell=next_cell,
                path=path,
                dead_ends=dead_ends,
                pseudo_line=pseudo_line,
                code_line=code_line,
                description=description,
                status=status,
                result=result,
                is_finished=is_finished,
            )
        )
        step_number += 1

    push(
        "init",
        start,
        None,
        1,
        2,
        f"从起点 {_cell_key(start)} 开始执行 DFS，按上、右、下、左的顺序尝试移动。",
        "initializing",
    )

    def dfs(cell: Cell) -> bool:
        visited.add(cell)
        trial_path.append(cell)
        push(
            "visit",
            cell,
            None,
            6,
            6,
            f"访问格子 {_cell_key(cell)}，标记为 visited，并加入当前尝试路径。",
            "visit",
        )

        if cell == target:
            final_path[:] = list(trial_path)
            push(
                "found",
                cell,
                None,
                8,
                7,
                f"当前格子是终点 {_cell_key(target)}，DFS 成功，当前尝试路径转为最终路径。",
                "found",
                path_override=final_path,
                result=f"找到路径：移动步数 {len(final_path) - 1}，路径节点数 {len(final_path)}。",
                is_finished=True,
            )
            return True

        moved = False
        for neighbor in _neighbors(cell, grid):
            if neighbor in visited:
                push(
                    "skip",
                    cell,
                    neighbor,
                    4,
                    8,
                    f"相邻格子 {_cell_key(neighbor)} 已经访问过，跳过这个方向。",
                    "skip",
                )
                continue

            moved = True
            push(
                "move",
                cell,
                neighbor,
                10,
                9,
                f"从 {_cell_key(cell)} 尝试移动到 {_cell_key(neighbor)}。",
                "move",
            )
            if dfs(neighbor):
                return True
            push(
                "backtrack",
                cell,
                neighbor,
                13,
                11,
                f"从 {_cell_key(neighbor)} 没有找到终点，回溯到 {_cell_key(cell)} 继续尝试其它方向。",
                "backtrack",
            )

        if not moved or cell not in {start, target}:
            dead_ends.add(cell)
        if trial_path and trial_path[-1] == cell:
            trial_path.pop()
        push(
            "dead-end",
            cell,
            None,
            14,
            12,
            f"格子 {_cell_key(cell)} 的所有方向都无法通向终点，标记为 dead end。",
            "backtrack",
        )
        return False

    found = dfs(start)
    if not found:
        push(
            "fail",
            None,
            None,
            15,
            13,
            "所有可达格子都已尝试并回溯，仍未到达终点，迷宫无解。",
            "fail",
            path_override=[],
            result=f"无解：从 {_cell_key(start)} 到 {_cell_key(target)} 不存在可通行路径。",
            is_finished=True,
        )

    return steps


def _generate_bfs_steps(grid: Grid, start: Cell, target: Cell, strategy: str) -> list[dict[str, Any]]:
    visited: set[Cell] = {start}
    dead_ends: set[Cell] = set()
    previous: dict[Cell, Cell | None] = {start: None}
    queue: deque[Cell] = deque([start])
    steps: list[dict[str, Any]] = []
    step_number = 1

    def push(
        step_type: str,
        current: Cell | None,
        next_cell: Cell | None,
        path: list[Cell],
        pseudo_line: int,
        code_line: int,
        description: str,
        status: str,
        result: str = "迷宫搜索进行中",
        is_finished: bool = False,
    ) -> None:
        nonlocal step_number
        steps.append(
            _create_step(
                step=step_number,
                step_type=step_type,
                grid=grid,
                start=start,
                target=target,
                strategy=strategy,
                visited=visited,
                frontier=list(queue),
                current=current,
                next_cell=next_cell,
                path=path,
                dead_ends=dead_ends,
                pseudo_line=pseudo_line,
                code_line=code_line,
                description=description,
                status=status,
                result=result,
                is_finished=is_finished,
            )
        )
        step_number += 1

    push(
        "init",
        start,
        None,
        [start],
        1,
        16,
        f"从起点 {_cell_key(start)} 开始执行 BFS，将起点加入队列。",
        "initializing",
    )

    # BFS 使用队列按层次扩展节点，frontier 和 visited 用于展示搜索边界如何向外推进。
    while queue:
        current = queue.popleft()
        current_path = _build_path(previous, start, current)
        push(
            "visit",
            current,
            None,
            current_path,
            6,
            18,
            f"从队列取出格子 {_cell_key(current)}，标记为当前处理位置。",
            "visit",
        )

        if current == target:
            final_path = _build_path(previous, start, target)
            push(
                "found",
                current,
                None,
                final_path,
                8,
                19,
                f"到达终点 {_cell_key(target)}，沿 parent 表回溯得到最终路径。",
                "found",
                result=f"找到路径：移动步数 {len(final_path) - 1}，路径节点数 {len(final_path)}。",
                is_finished=True,
            )
            return steps

        expanded = False
        for neighbor in _neighbors(current, grid):
            if neighbor in visited:
                continue

            expanded = True
            push(
                "move",
                current,
                neighbor,
                current_path,
                10,
                20,
                f"发现未访问邻居 {_cell_key(neighbor)}，准备加入 BFS 队列。",
                "move",
            )
            visited.add(neighbor)
            previous[neighbor] = current
            queue.append(neighbor)
            push(
                "enqueue",
                current,
                neighbor,
                _build_path(previous, start, neighbor),
                11,
                21,
                f"记录 {_cell_key(neighbor)} 的 parent 为 {_cell_key(current)}，并加入 frontier。",
                "queued",
            )

        if not expanded and current not in {start, target}:
            dead_ends.add(current)

    push(
        "fail",
        None,
        None,
        [],
        15,
        24,
        "队列为空，所有可达格子都处理完毕，仍未找到终点。",
        "fail",
        result=f"无解：从 {_cell_key(start)} 到 {_cell_key(target)} 不存在可通行路径。",
        is_finished=True,
    )
    return steps


def create_random_maze_input() -> dict[str, Any]:
    cases = [
        DEFAULT_MAZE_INPUT,
        {
            "rows": 10,
            "cols": 16,
            "start": [1, 1],
            "target": [8, 14],
            "strategy": random.choice(["dfs", "bfs"]),
            "grid": [
                [1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1],
                [1, 0, 0, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0, 0, 0, 1],
                [1, 0, 1, 1, 1, 0, 1, 0, 1, 0, 1, 0, 1, 1, 0, 1],
                [1, 0, 1, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 1],
                [1, 0, 1, 0, 1, 1, 1, 0, 1, 1, 1, 1, 0, 1, 0, 1],
                [1, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0, 1],
                [1, 1, 1, 0, 1, 0, 1, 1, 1, 1, 0, 1, 1, 1, 0, 1],
                [1, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 1, 0, 1],
                [1, 0, 1, 0, 0, 0, 1, 1, 0, 0, 0, 1, 0, 0, 0, 1],
                [1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1],
            ],
        },
    ]
    case = random.choice(cases)
    return {
        **case,
        "grid": [list(row) for row in case["grid"]],
        "strategy": random.choice(["dfs", "bfs"]),
    }


def evaluate_maze_test(test: dict[str, Any]) -> dict[str, Any]:
    steps = generate_maze_steps(test["input"])
    final_step = steps[-1]
    path = final_step["data"].get("path", [])
    expected_path_exists = test.get("expectedPathExists")
    passed = (
        final_step["resultStatus"] == test.get("expectedStatus")
        and (bool(path) if expected_path_exists is not None else True) == expected_path_exists
    )
    return {
        "testId": test["id"],
        "title": test["title"],
        "expected": test["expected"],
        "actual": final_step["result"],
        "passed": passed,
        "finalStep": final_step,
    }
