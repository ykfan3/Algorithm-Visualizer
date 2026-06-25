<script setup lang="ts">
/**
 * Dijkstra 可视化组件。
 * 根据后端 step 中的 visited、frontier、current、neighbor、distanceMap 和 path 展示网格最短路径搜索。
 * 状态颜色经过人工调整，避免最终路径和普通访问区域混淆。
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
const isGridData = computed(() => data.value.mode === "grid" && Number(data.value.rows) > 0 && Number(data.value.cols) > 0);
const rows = computed(() => Number(data.value.rows ?? 0));
const cols = computed(() => Number(data.value.cols ?? 0));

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
const end = computed(() => asCell(data.value.end));
const current = computed(() => asCell(data.value.currentCell));
const neighbor = computed(() => asCell(data.value.neighborCell));
const walls = computed(() => cellSet("walls"));
const visited = computed(() => cellSet("visited"));
const frontier = computed(() => cellSet("frontier"));
const path = computed(() => cellSet("path"));
const distanceMap = computed(() => (data.value.distanceMap ?? {}) as Record<string, string | number>);

function isStart(cell: GridCell) {
  return cellKey(cell) === cellKey(start.value);
}

function isEnd(cell: GridCell) {
  return cellKey(cell) === cellKey(end.value);
}

function statusText(status: unknown) {
  const statusMap: Record<string, string> = {
    initializing: "初始化",
    selecting: "选择节点",
    visiting: "访问节点",
    relaxing: "检查邻居",
    updated: "距离更新",
    skipped: "无需更新",
    done: "完成",
    unreachable: "不可达",
  };
  return typeof status === "string" ? statusMap[status] ?? status : "";
}
</script>

<template>
  <div v-if="!step" class="placeholder-visual">
    <div>
      <strong>Dijkstra Grid Visualization</strong>
      <span>网格、起点、终点、墙体和搜索过程将在这里显示。</span>
    </div>
  </div>

  <div v-else-if="!isGridData" class="placeholder-visual">
    <div>
      <strong>Dijkstra Grid Visualization</strong>
      <span>当前步骤还是旧版图数据。请点击右侧 Input 的 Apply，重新生成网格搜索步骤。</span>
    </div>
  </div>

  <div v-else class="dijkstra-grid-view">
    <div
      class="dijkstra-status"
      :class="{
        done: data.status === 'done',
        relaxing: data.status === 'relaxing' || data.status === 'updated'
      }"
    >
      <div>
        <strong>Start / End</strong>
        <span>{{ cellKey(start) }} -> {{ cellKey(end) }}</span>
      </div>
      <div>
        <strong>Current</strong>
        <span>{{ cellKey(current) || "无" }}</span>
      </div>
      <div>
        <strong>Visited</strong>
        <span>{{ visited.size }} cells</span>
      </div>
      <div>
        <strong>Status</strong>
        <span>{{ statusText(data.status) }}</span>
      </div>
    </div>

    <div class="pathfinding-layout">
      <div
        class="path-grid"
        :style="{ gridTemplateColumns: `repeat(${cols}, minmax(18px, 1fr))` }"
      >
        <div
          v-for="cell in cells"
          :key="cellKey(cell)"
          class="path-cell"
          :class="{
            wall: walls.has(cellKey(cell)),
            start: isStart(cell),
            target: isEnd(cell),
            visited: visited.has(cellKey(cell)),
            frontier: frontier.has(cellKey(cell)),
            current: cellKey(cell) === cellKey(current),
            neighbor: cellKey(cell) === cellKey(neighbor),
            path: path.has(cellKey(cell))
          }"
          :title="`${cellKey(cell)} · dist ${distanceMap[cellKey(cell)] ?? '∞'}`"
        >
          <span v-if="isStart(cell)">S</span>
          <span v-else-if="isEnd(cell)">T</span>
        </div>
      </div>

      <div class="path-stats">
        <div>
          <strong>Current Distance</strong>
          <p>{{ current ? distanceMap[cellKey(current)] ?? "∞" : "无" }}</p>
        </div>
        <div>
          <strong>Neighbor Distance</strong>
          <p>{{ neighbor ? distanceMap[cellKey(neighbor)] ?? "∞" : "无" }}</p>
        </div>
        <div>
          <strong>Frontier</strong>
          <p>{{ frontier.size }} cells</p>
        </div>
        <div>
          <strong>Target Distance</strong>
          <p>{{ end ? distanceMap[cellKey(end)] ?? "∞" : "∞" }}</p>
        </div>
      </div>
    </div>

    <StepHistoryDescription :step="step" :steps="steps" :current-index="currentStepIndex" />

    <div class="visual-legend">
      <span><i class="legend-start"></i>起点</span>
      <span><i class="legend-target"></i>终点</span>
      <span><i class="legend-wall"></i>墙体</span>
      <span><i class="legend-frontier"></i>候选区域</span>
      <span><i class="legend-compare"></i>当前 / 邻居</span>
      <span><i class="legend-found"></i>最短路径</span>
    </div>
  </div>
</template>
