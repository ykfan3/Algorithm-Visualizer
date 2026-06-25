<script setup lang="ts">
/**
 * 算法可视化统一入口。
 *
 * 当前系统支持多个算法，但它们都通过统一的 ExecutionStep 数据结构驱动。
 * 本组件根据当前 algorithmId 选择对应的可视化组件，再把当前 step 传入具体组件渲染。
 * 这样可以避免每个算法都单独维护一套播放逻辑。
 */
import type { AlgorithmDetail, ExecutionStep } from "../types/algorithm";
import BinarySearchVisualizer from "./BinarySearchVisualizer.vue";
import BubbleSortVisualizer from "./BubbleSortVisualizer.vue";
import DijkstraVisualizer from "./DijkstraVisualizer.vue";
import MazeVisualizer from "./MazeVisualizer.vue";
import QuickSortVisualizer from "./QuickSortVisualizer.vue";

defineProps<{
  algorithm: AlgorithmDetail | null;
  step: ExecutionStep | null;
  steps: ExecutionStep[];
  currentStepIndex: number;
}>();
</script>

<template>
  <div class="visualization">
    <BinarySearchVisualizer
      v-if="algorithm?.id === 'binary-search'"
      :step="step"
      :steps="steps"
      :current-step-index="currentStepIndex"
    />
    <QuickSortVisualizer
      v-else-if="algorithm?.id === 'quick-sort'"
      :step="step"
      :steps="steps"
      :current-step-index="currentStepIndex"
    />
    <BubbleSortVisualizer
      v-else-if="algorithm?.id === 'bubble-sort'"
      :step="step"
      :steps="steps"
      :current-step-index="currentStepIndex"
    />
    <DijkstraVisualizer
      v-else-if="algorithm?.id === 'dijkstra'"
      :step="step"
      :steps="steps"
      :current-step-index="currentStepIndex"
    />
    <MazeVisualizer
      v-else-if="algorithm?.id === 'maze'"
      :step="step"
      :steps="steps"
      :current-step-index="currentStepIndex"
    />
    <div v-else class="placeholder-visual">
      <div>
        <strong>{{ algorithm?.name ?? "Algorithm" }} Visualization</strong>
        <span>This algorithm will be connected to execution steps in a later stage.</span>
      </div>
    </div>
  </div>
</template>


