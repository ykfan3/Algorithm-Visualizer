<script setup lang="ts">
/**
 * 快速排序可视化组件。
 * 根据 step 中的 pivot、左右指针、比较位置、交换位置和递归区间高亮数组元素，
 * 用于展示分区和递归推进过程。
 */
import { computed } from "vue";
import type { ExecutionStep } from "../types/algorithm";
import StepHistoryDescription from "./StepHistoryDescription.vue";

const props = defineProps<{
  step: ExecutionStep | null;
  steps: ExecutionStep[];
  currentStepIndex: number;
}>();

const data = computed(() => props.step?.data ?? {});
const array = computed(() => (Array.isArray(data.value.array) ? (data.value.array as number[]) : []));
const range = computed(() => (Array.isArray(data.value.range) ? (data.value.range as number[]) : []));
const compareIndices = computed(() =>
  Array.isArray(data.value.compareIndices) ? (data.value.compareIndices as number[]) : []
);
const swapIndices = computed(() =>
  Array.isArray(data.value.swapIndices) ? (data.value.swapIndices as number[]) : []
);
const sortedIndices = computed(() =>
  Array.isArray(data.value.sortedIndices) ? (data.value.sortedIndices as number[]) : []
);

function isInRange(index: number) {
  return range.value.length === 2 && index >= range.value[0] && index <= range.value[1];
}

function isPointer(index: number, key: "left" | "right") {
  return data.value[key] === index;
}

function statusText(status: unknown) {
  const statusMap: Record<string, string> = {
    partitioning: "分区中",
    swapping: "交换中",
    recursing: "递归中",
    base: "递归边界",
    done: "排序完成",
  };
  return typeof status === "string" ? statusMap[status] ?? status : "";
}
</script>

<template>
  <div v-if="!step" class="placeholder-visual">
    <div>
      <strong>Quick Sort Visualization</strong>
      <span>数组、pivot、左右指针和递归区间将在这里显示。</span>
    </div>
  </div>

  <div v-else class="quick-sort-view">
    <div
      class="quick-status"
      :class="{
        done: data.status === 'done',
        swapping: data.status === 'swapping'
      }"
    >
      <div>
        <strong>Pivot</strong>
        <span>{{ data.pivotValue ?? "无" }}</span>
      </div>
      <div>
        <strong>Range</strong>
        <span>{{ range.length === 2 ? `${range[0]} 到 ${range[1]}` : "空区间" }}</span>
      </div>
      <div>
        <strong>Pointers</strong>
        <span>left: {{ data.left ?? "无" }} · right: {{ data.right ?? "无" }}</span>
      </div>
      <div>
        <strong>Status</strong>
        <span>{{ statusText(data.status) }}</span>
      </div>
    </div>

    <div class="quick-array">
      <div
        v-for="(value, index) in array"
        :key="index"
        class="quick-cell"
        :class="{
          'in-range': isInRange(index),
          pivot: data.pivotIndex === index,
          compare: compareIndices.includes(index),
          swap: swapIndices.includes(index),
          sorted: sortedIndices.includes(index)
        }"
      >
        <div class="cell-index">{{ index }}</div>
        <div class="cell-value">{{ value }}</div>
        <div class="pointer-stack">
          <span v-if="data.pivotIndex === index" class="pointer-label pivot">pivot</span>
          <span v-if="isPointer(index, 'left')" class="pointer-label left">left</span>
          <span v-if="isPointer(index, 'right')" class="pointer-label right">right</span>
        </div>
      </div>
    </div>

    <StepHistoryDescription :step="step" :steps="steps" :current-index="currentStepIndex" />

    <div class="visual-legend">
      <span><i class="legend-range"></i>当前区间</span>
      <span><i class="legend-pivot"></i>pivot</span>
      <span><i class="legend-compare"></i>当前比较</span>
      <span><i class="legend-swap"></i>交换元素</span>
      <span><i class="legend-found"></i>已确定</span>
      <span><i class="legend-left"></i>left</span>
      <span><i class="legend-right"></i>right</span>
    </div>
  </div>
</template>
