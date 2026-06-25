# 算法接口路由。
# 主要负责算法列表查询、随机输入生成、测试用例运行和 steps 生成。
# 前端点击 Apply 后，会调用 steps 生成接口，后端返回完整步骤列表。
# 不同算法由小组成员提供过程拆解思路，最终统一接入此路由。
from fastapi import APIRouter, HTTPException, Request

from ..schemas import StepsRequest
from ..services.auth import get_user_from_request
from ..services.records import save_execution_record
from ..services.learning_questions import enrich_steps_with_questions
from ..services.algorithm_catalog import (
    ALGORITHMS,
    get_algorithm_detail,
    get_algorithm_summary,
)
from ..services.binary_search import (
    create_random_binary_input,
    evaluate_binary_search_test,
    generate_binary_search_steps,
)
from ..services.bubble_sort import (
    create_random_bubble_sort_input,
    evaluate_bubble_sort_test,
    generate_bubble_sort_steps,
)
from ..services.dijkstra import (
    create_random_dijkstra_input,
    evaluate_dijkstra_test,
    generate_dijkstra_steps,
)
from ..services.maze import (
    create_random_maze_input,
    evaluate_maze_test,
    generate_maze_steps,
)
from ..services.quick_sort import (
    create_random_quick_sort_input,
    evaluate_quick_sort_test,
    generate_quick_sort_steps,
)

router = APIRouter(tags=["algorithms"])


@router.get("/algorithms")
def list_algorithms() -> list[dict]:
    return [get_algorithm_summary(item) for item in ALGORITHMS]


@router.get("/algorithms/{algorithm_id}")
def get_algorithm(algorithm_id: str) -> dict:
    algorithm = get_algorithm_detail(algorithm_id)
    if not algorithm:
        raise HTTPException(status_code=404, detail="Algorithm not found.")
    return algorithm


@router.post("/algorithms/{algorithm_id}/steps")
def generate_steps(algorithm_id: str, request: StepsRequest, http_request: Request) -> dict:
    algorithm = get_algorithm_detail(algorithm_id)
    if not algorithm:
        raise HTTPException(status_code=404, detail="Algorithm not found.")

    try:
        if algorithm_id == "binary-search":
            steps = generate_binary_search_steps(request.input)
        elif algorithm_id == "quick-sort":
            steps = generate_quick_sort_steps(request.input)
        elif algorithm_id == "bubble-sort":
            steps = generate_bubble_sort_steps(request.input)
        elif algorithm_id == "dijkstra":
            steps = generate_dijkstra_steps(request.input)
        elif algorithm_id == "maze":
            steps = generate_maze_steps(request.input)
        else:
            raise HTTPException(status_code=501, detail="This algorithm is planned for a later stage.")
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    steps = enrich_steps_with_questions(algorithm_id, steps)
    final_step = steps[-1] if steps else {}
    final_result = str(final_step.get("result") or final_step.get("description") or "")
    user = get_user_from_request(http_request)
    execution_record_id = None
    try:
        execution_record_id = save_execution_record(user["id"] if user else None, algorithm_id, request.input, final_result, len(steps))
    except Exception:
        pass

    return {
        "algorithmId": algorithm_id,
        "input": request.input,
        "executionRecordId": execution_record_id,
        "steps": steps,
    }


@router.post("/algorithms/{algorithm_id}/random-input")
def random_input(algorithm_id: str) -> dict:
    algorithm = get_algorithm_detail(algorithm_id)
    if not algorithm:
        raise HTTPException(status_code=404, detail="Algorithm not found.")

    if algorithm_id == "binary-search":
        return {"input": create_random_binary_input()}
    if algorithm_id == "quick-sort":
        return {"input": create_random_quick_sort_input()}
    if algorithm_id == "bubble-sort":
        return {"input": create_random_bubble_sort_input()}
    if algorithm_id == "dijkstra":
        return {"input": create_random_dijkstra_input()}
    if algorithm_id == "maze":
        return {"input": create_random_maze_input()}

    return {"input": algorithm["defaultInput"]}


@router.post("/algorithms/{algorithm_id}/tests/{test_id}/run")
def run_test(algorithm_id: str, test_id: str) -> dict:
    algorithm = get_algorithm_detail(algorithm_id)
    if not algorithm:
        raise HTTPException(status_code=404, detail="Algorithm not found.")

    test = next((item for item in algorithm["tests"] if item["id"] == test_id), None)
    if not test or "input" not in test:
        raise HTTPException(status_code=404, detail="Test case not found.")

    try:
        if algorithm_id == "binary-search":
            return evaluate_binary_search_test(test)
        if algorithm_id == "quick-sort":
            return evaluate_quick_sort_test(test)
        if algorithm_id == "bubble-sort":
            return evaluate_bubble_sort_test(test)
        if algorithm_id == "dijkstra":
            return evaluate_dijkstra_test(test)
        if algorithm_id == "maze":
            return evaluate_maze_test(test)
        raise HTTPException(status_code=501, detail="This algorithm test is planned for a later stage.")
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
