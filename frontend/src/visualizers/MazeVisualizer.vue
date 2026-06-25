<script setup lang="ts">
/**
 * 迷宫求解可视化组件。
 * 根据 step 中的 visited、frontier、deadEnds、path、current 和 nextCell 展示 DFS/BFS 搜索过程。
 * final path、dead end 和 visited 分开渲染，便于课堂讲解搜索与回溯。
 */
import { computed } from "vue";
import type { ExecutionStep } from "../types/algorithm";
import StepHistoryDescription from "./StepHistoryDescription.vue";

interface GridCell {
  row: number;
  col: number;
}

const props = defineProps<{
  step: ExecutionStep | null;
  steps: ExecutionStep[];
  currentStepIndex: number;
}>();

const data = computed(() => props.step?.data ?? {});
const isMazeData = computed(() => data.value.mode === "maze" && Number(data.value.rows) > 0 && Number(data.value.cols) > 0);
const rows = computed(() => Number(data.value.rows ?? 0));
const cols = computed(() => Number(data.value.cols ?? 0));
const grid = computed(() => (Array.isArray(data.value.grid) ? (data.value.grid as number[][]) : []));

const cells = computed(() => {
  const result: GridCell[] = [];
  for (let row = 0; row < rows.value; row += 1) {
    for (let col = 0; col < cols.value; col += 1) {
      result.push({ row, col });
    }
  }
  return result;
});

function cellKey(cell: GridCell | null | undefined) {
  return cell ? `${cell.row},${cell.col}` : "";
}

function asCell(value: unknown): GridCell | null {
  if (
    typeof value === "object" &&
    value !== null &&
    "row" in value &&
    "col" in value &&
    typeof (value as GridCell).row === "number" &&
    typeof (value as GridCell).col === "number"
  ) {
    return value as GridCell;
  }
  return null;
}

function cellSet(name: string) {
  const values = Array.isArray(data.value[name]) ? (data.value[name] as GridCell[]) : [];
  return new Set(values.map(cellKey));
}

const start = computed(() => asCell(data.value.start));
const target = computed(() => asCell(data.value.target ?? data.value.end));
const current = computed(() => asCell(data.value.currentCell));
const nextCell = computed(() => asCell(data.value.nextCell));
const visited = computed(() => cellSet("visited"));
const frontier = computed(() => cellSet("frontier"));
const path = computed(() => cellSet("path"));
const deadEnds = computed(() => cellSet("deadEnds"));

function isWall(cell: GridCell) {
  return grid.value[cell.row]?.[cell.col] === 1;
}

function isStart(cell: GridCell) {
  return cellKey(cell) === cellKey(start.value);
}

function isTarget(cell: GridCell) {
  return cellKey(cell) === cellKey(target.value);
}

function strategyText(strategy: unknown) {
  return strategy === "bfs" ? "BFS 广度优先" : "DFS 深度优先";
}

function statusText(status: unknown) {
  const statusMap: Record<string, string> = {
    initializing: "初始化",
    visit: "访问",
    move: "移动",
    skip: "跳过",
    queued: "加入队列",
    backtrack: "回溯",
    found: "找到路径",
    fail: "无解",
  };
  return typeof status === "string" ? statusMap[status] ?? status : "";
}
</script>

<template>
  <div v-if="!step" class="placeholder-visual">
    <div>
      <strong>Maze Solver Visualization</strong>
      <span>迷宫、搜索策略、访问区域、回溯死路和最终路径会在这里显示。</span>
    </div>
  </div>

  <div v-else-if="!isMazeData" class="placeholder-visual">
    <div>
      <strong>Maze Solver Visualization</strong>
      <span>当前步骤不是迷宫数据，请点击右侧 Input 的 Apply 重新生成步骤。</span>
    </div>
  </div>

  <div v-else class="maze-grid-view">
    <div
      class="maze-status"
      :class="{
        done: data.status === 'found',
        active: data.status === 'move' || data.status === 'queued',
        failure: data.status === 'fail'
      }"
    >
      <div>
        <strong>Strategy</strong>
        <span>{{ strategyText(data.strategy) }}</span>
      </div>
      <div>
        <strong>Current</strong>
        <span>{{ cellKey(current) || "无" }}</span>
      </div>
      <div>
        <strong>Visited</strong>
        <span>{{ visited.size }}</span>
      </div>
      <div>
        <strong>Dead Ends</strong>
        <span>{{ deadEnds.size }}</span>
      </div>
      <div>
        <strong>Path Length</strong>
        <span>{{ path.size }}</span>
      </div>
      <div>
        <strong>Status</strong>
        <span>{{ statusText(data.status) }}</span>
      </div>
    </div>

    <div class="maze-board-wrap">
      <div
        class="maze-board"
        :style="{ gridTemplateColumns: `repeat(${cols}, 32px)` }"
      >
        <div
          v-for="cell in cells"
          :key="cellKey(cell)"
          class="maze-cell"
          :class="{
            wall: isWall(cell),
            empty: !isWall(cell),
            visited: visited.has(cellKey(cell)),
            frontier: frontier.has(cellKey(cell)),
            'dead-end': deadEnds.has(cellKey(cell)),
            path: path.has(cellKey(cell)),
            current: cellKey(cell) === cellKey(current),
            neighbor: cellKey(cell) === cellKey(nextCell),
            start: isStart(cell),
            target: isTarget(cell)
          }"
          :title="`${cellKey(cell)} 搜索状态`"
        >
          <span v-if="isStart(cell)">S</span>
          <span v-else-if="isTarget(cell)">T</span>
        </div>
      </div>
    </div>

    <StepHistoryDescription :step="step" :steps="steps" :current-index="currentStepIndex" />

    <div class="visual-legend">
      <span><i class="legend-empty"></i>通道</span>
      <span><i class="legend-wall"></i>墙体</span>
      <span><i class="legend-start"></i>起点</span>
      <span><i class="legend-target"></i>终点</span>
      <span><i class="legend-visited"></i>已访问</span>
      <span><i class="legend-frontier"></i>前沿</span>
      <span><i class="legend-compare"></i>当前 / 尝试</span>
      <span><i class="legend-dead-end"></i>死路</span>
      <span><i class="legend-final-path"></i>最终路径</span>
    </div>
  </div>
</template>
