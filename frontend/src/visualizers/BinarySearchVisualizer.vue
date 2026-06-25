<script setup lang="ts">
/**
 * 二分查找可视化组件。
 * 根据当前 step 中的 left、mid、right、target 和 range 展示查找区间变化。
 * 组件只渲染后端返回的状态，不重新执行二分查找逻辑。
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

function isInRange(index: number) {
  return range.value.length === 2 && index >= range.value[0] && index <= range.value[1];
}

function isPointer(index: number, key: "left" | "mid" | "right") {
  return data.value[key] === index;
}

function formatStatus(status: unknown) {
  const statusMap: Record<string, string> = {
    searching: "查找中",
    found: "查找成功",
    "not-found": "查找失败",
  };
  return typeof status === "string" ? statusMap[status] ?? status : "";
}
</script>

<template>
  <div v-if="!step" class="placeholder-visual">
    <div>
      <strong>Binary Search Visualization</strong>
      <span>数组、指针和查找区间将在这里显示。</span>
    </div>
  </div>

  <div v-else class="binary-search-view">
    <div
      class="binary-status"
      :class="{
        success: data.status === 'found',
        failure: data.status === 'not-found'
      }"
    >
      <div>
        <strong>Target</strong>
        <span>{{ data.target }}</span>
      </div>
      <div>
        <strong>Range</strong>
        <span>{{ range.length === 2 ? `${range[0]} 到 ${range[1]}` : "空区间" }}</span>
      </div>
      <div>
        <strong>Compare</strong>
        <span>
          {{
            data.compareIndex === null || data.compareIndex === undefined
              ? "无"
              : `array[${data.compareIndex}] = ${data.compareValue}`
          }}
        </span>
      </div>
      <div>
        <strong>Status</strong>
        <span>{{ formatStatus(data.status) }}</span>
      </div>
    </div>

    <div class="binary-array">
      <div
        v-for="(value, index) in array"
        :key="index"
        class="binary-cell"
        :class="{
          'in-range': isInRange(index),
          compare: data.compareIndex === index,
          found: data.foundIndex === index
        }"
      >
        <div class="cell-index">{{ index }}</div>
        <div class="cell-value">{{ value }}</div>
        <div class="pointer-stack">
          <span v-if="isPointer(index, 'left')" class="pointer-label left">left</span>
          <span v-if="isPointer(index, 'mid')" class="pointer-label mid">mid</span>
          <span v-if="isPointer(index, 'right')" class="pointer-label right">right</span>
        </div>
      </div>
    </div>

    <StepHistoryDescription :step="step" :steps="steps" :current-index="currentStepIndex" />

    <div class="visual-legend">
      <span><i class="legend-range"></i>查找区间</span>
      <span><i class="legend-compare"></i>当前比较</span>
      <span><i class="legend-found"></i>找到目标</span>
      <span><i class="legend-left"></i>left</span>
      <span><i class="legend-mid"></i>mid</span>
      <span><i class="legend-right"></i>right</span>
    </div>
  </div>
</template>
