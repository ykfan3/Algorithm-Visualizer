<script setup lang="ts">
/**
 * 冒泡排序可视化组件。
 * 根据 step 中的 compareIndices、swapIndices 和 sortedBoundary 展示相邻比较、交换和尾部有序区间。
 * 前端只负责状态映射，不在组件内重新执行排序算法。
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

function isPointer(index: number, key: "compareLeft" | "compareRight") {
  return data.value[key] === index;
}

function statusText(status: unknown) {
  const statusMap: Record<string, string> = {
    pass: "本轮扫描",
    comparing: "比较相邻元素",
    swapping: "交换元素",
    sorted: "尾部有序",
    "early-stop": "提前结束",
    done: "排序完成",
  };
  return typeof status === "string" ? statusMap[status] ?? status : "";
}
</script>

<template>
  <div v-if="!step" class="placeholder-visual">
    <div>
      <strong>Bubble Sort Visualization</strong>
      <span>相邻元素比较、交换过程和已排序尾部区间将在这里显示。</span>
    </div>
  </div>

  <div v-else class="quick-sort-view bubble-sort-view">
    <div
      class="quick-status"
      :class="{
        done: data.status === 'done',
        swapping: data.status === 'swapping'
      }"
    >
      <div>
        <strong>Pass</strong>
        <span>{{ data.passIndex === null || data.passIndex === undefined ? "无" : Number(data.passIndex) + 1 }}</span>
      </div>
      <div>
        <strong>Range</strong>
        <span>{{ range.length === 2 ? `${range[0]} 到 ${range[1]}` : "空区间" }}</span>
      </div>
      <div>
        <strong>Compare</strong>
        <span>
          {{ data.compareLeft === null || data.compareLeft === undefined ? "无" : `${data.compareLeft} 和 ${data.compareRight}` }}
        </span>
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
          compare: compareIndices.includes(index),
          swap: swapIndices.includes(index),
          sorted: sortedIndices.includes(index)
        }"
      >
        <div class="cell-index">{{ index }}</div>
        <div class="cell-value">{{ value }}</div>
        <div class="pointer-stack">
          <span v-if="isPointer(index, 'compareLeft')" class="pointer-label left">j</span>
          <span v-if="isPointer(index, 'compareRight')" class="pointer-label right">j+1</span>
        </div>
      </div>
    </div>

    <StepHistoryDescription :step="step" :steps="steps" :current-index="currentStepIndex" />

    <div class="visual-legend">
      <span><i class="legend-range"></i>未排序区间</span>
      <span><i class="legend-compare"></i>当前比较</span>
      <span><i class="legend-swap"></i>交换元素</span>
      <span><i class="legend-found"></i>已排序</span>
      <span><i class="legend-left"></i>j</span>
      <span><i class="legend-right"></i>j+1</span>
    </div>
  </div>
</template>
