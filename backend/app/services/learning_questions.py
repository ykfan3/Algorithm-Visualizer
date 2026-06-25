from __future__ import annotations

# 学习问题注入模块。
# 后端生成算法 steps 后，本模块会在关键步骤上追加可选 question 字段。
# 前端学习模式开启时，如果当前 step 带有 question，就暂停播放并弹出交互题。
# 问题内容结合各成员负责的算法过程拆解进行整理，最终由小组人工筛选和验证。

from copy import deepcopy
from typing import Any

Question = dict[str, Any]
Step = dict[str, Any]


def enrich_steps_with_questions(algorithm_id: str, steps: list[Step]) -> list[Step]:
    enriched = [dict(step) for step in steps]
    if algorithm_id == "binary-search":
        _attach_first(enriched, lambda step: step["type"] == "calculate-mid", _question(
            "BS-Q-001",
            "当前步骤为什么要计算 mid？",
            ["为了定位查找区间的中间元素", "为了重新排序数组", "为了删除目标值", "为了遍历所有元素"],
            "为了定位查找区间的中间元素",
            "二分查找每次比较中间元素，再根据比较结果缩小一半查找区间。",
            "二分查找 mid 计算",
        ))
        _attach_first(enriched, lambda step: step["type"] in {"move-right", "move-left", "found"}, _binary_branch_question)
    elif algorithm_id == "quick-sort":
        _attach_first(enriched, lambda step: step["type"] == "choose-pivot", _question(
            "QS-Q-001",
            "快速排序选择 pivot 的主要目的是什么？",
            ["作为分区基准", "作为最终最大值", "用于计算数组长度", "用于终止所有递归"],
            "作为分区基准",
            "pivot 用于把当前区间划分为不大于 pivot 和不小于 pivot 的两部分。",
            "快速排序 pivot",
        ))
        _attach_first(enriched, lambda step: step["type"] == "partition-done", _question(
            "QS-Q-002",
            "一次分区完成后，pivot 左右两侧分别表示什么？",
            ["左侧不大于 pivot，右侧不小于 pivot", "左侧全部无序，右侧全部无序", "左侧都是最大值，右侧都是最小值", "pivot 还需要继续移动"],
            "左侧不大于 pivot，右侧不小于 pivot",
            "分区结束时 pivot 已位于当前区间的最终位置，后续只需递归处理左右子区间。",
            "快速排序分区结果",
        ))
    elif algorithm_id == "bubble-sort":
        _attach_first(enriched, lambda step: step["type"] == "compare", _question(
            "BB-Q-001",
            "冒泡排序比较相邻元素时，如果左侧元素更大，应该怎么做？",
            ["交换两个元素", "直接结束算法", "删除右侧元素", "把 pivot 放到中间"],
            "交换两个元素",
            "冒泡排序通过相邻交换，让较大的元素逐步向右移动。",
            "冒泡排序相邻交换",
        ))
        _attach_first(enriched, lambda step: step["type"] in {"end-pass", "early-stop"}, _question(
            "BB-Q-002",
            "一轮冒泡结束后，当前未排序区间右端元素通常代表什么？",
            ["本轮最大值，位置已确定", "本轮最小值，需要继续左移", "随机元素，没有意义", "一定是 pivot"],
            "本轮最大值，位置已确定",
            "每一轮从左到右比较交换后，较大元素会不断右移，最终到达本轮未排序区间末尾。",
            "冒泡排序尾部有序区间",
        ))
    elif algorithm_id == "dijkstra":
        _attach_first(enriched, lambda step: step["type"] == "select-cell", _question(
            "DJ-Q-001",
            "Dijkstra 为什么每次选择当前距离最小的未访问节点？",
            ["因为它的最短距离可以被确定", "因为它一定是终点", "因为它边最多", "因为它还没有前驱"],
            "因为它的最短距离可以被确定",
            "在非负权图中，当前未访问节点里距离最小者不会再被更短路径改写，因此可以确定。",
            "Dijkstra 贪心选择",
        ))
        _attach_first(enriched, lambda step: step["type"] in {"relax-neighbor", "update-neighbor"}, _question(
            "DJ-Q-002",
            "如果经过当前节点到邻居的新距离更短，应该如何处理？",
            ["更新距离并记录前驱", "删除该邻居", "把距离设为无穷大", "立即回溯到起点"],
            "更新距离并记录前驱",
            "边松弛会用更短的候选距离更新距离表，并把前驱记录为当前节点，便于最终还原路径。",
            "Dijkstra 边松弛",
        ))
    elif algorithm_id == "maze":
        _attach_first(enriched, lambda step: step["type"] in {"visit", "move"}, _question(
            "MZ-Q-001",
            "迷宫搜索访问一个可通行格子后，通常需要做什么标记？",
            ["标记为已访问", "标记为墙体", "删除起点", "重置所有路径"],
            "标记为已访问",
            "标记 visited 可以避免重复搜索同一个格子，防止搜索陷入循环。",
            "迷宫搜索 visited 标记",
        ))
        _attach_first(enriched, lambda step: step["type"] in {"dead-end", "backtrack", "found", "fail"}, _maze_second_question)
    return enriched


def _question(id: str, title: str, options: list[str], answer: str, explanation: str, knowledge_point: str) -> Question:
    return {
        "id": id,
        "type": "single-choice",
        "title": title,
        "options": options,
        "answer": answer,
        "explanation": explanation,
        "knowledgePoint": knowledge_point,
    }


def _attach_first(steps: list[Step], predicate: Any, question_or_factory: Question | Any) -> None:
    for step in steps:
        if predicate(step):
            question = question_or_factory(step) if callable(question_or_factory) else question_or_factory
            step["question"] = deepcopy(question)
            return


def _binary_branch_question(step: Step) -> Question:
    if step["type"] == "move-right":
        return _question(
            "BS-Q-002",
            "当前 array[mid] 小于 target，下一步应该如何调整查找区间？",
            ["right = mid - 1", "left = mid + 1", "return mid", "重新排序数组"],
            "left = mid + 1",
            "当 array[mid] 小于 target 时，目标值只可能出现在 mid 右侧，因此应更新 left = mid + 1。",
            "二分查找区间更新",
        )
    if step["type"] == "move-left":
        return _question(
            "BS-Q-002",
            "当前 array[mid] 大于 target，下一步应该如何调整查找区间？",
            ["left = mid + 1", "right = mid - 1", "return mid", "重新排序数组"],
            "right = mid - 1",
            "当 array[mid] 大于 target 时，目标值只可能出现在 mid 左侧，因此应更新 right = mid - 1。",
            "二分查找区间更新",
        )
    return _question(
        "BS-Q-002",
        "当 array[mid] 等于 target 时，算法应该执行什么操作？",
        ["返回 mid", "left = mid + 1", "right = mid - 1", "继续随机查找"],
        "返回 mid",
        "当前中间元素已经等于目标值，mid 就是目标位置，算法可以终止并返回。",
        "二分查找终止条件",
    )


def _maze_second_question(step: Step) -> Question:
    if step["type"] in {"dead-end", "backtrack"}:
        return _question(
            "MZ-Q-002",
            "当前格子四周都无法继续前进时，DFS 应该如何处理？",
            ["回溯到上一个格子", "把终点改成当前位置", "清空 visited", "把所有墙体删除"],
            "回溯到上一个格子",
            "DFS 遇到死路时需要撤销当前尝试路径，回到上一个分支继续尝试其他方向。",
            "DFS 回溯",
        )
    if step["type"] == "fail":
        return _question(
            "MZ-Q-002",
            "BFS 队列为空仍未找到终点，说明什么？",
            ["终点不可达", "起点一定错误", "所有墙体都可通行", "已经找到最短路径"],
            "终点不可达",
            "队列为空表示所有可达格子都已经扩展，仍未遇到终点，因此不存在可行路径。",
            "BFS 无解判断",
        )
    return _question(
        "MZ-Q-002",
        "BFS 为什么通常可以在无权网格中找到最短路径？",
        ["因为它按层扩展 frontier", "因为它优先走最深路径", "因为它忽略 visited", "因为它会随机选择方向"],
        "因为它按层扩展 frontier",
        "BFS 一层一层扩展，第一次到达终点时经过的边数最少，因此可得到无权图最短路径。",
        "BFS frontier 与最短路径",
    )
