<script setup lang="ts">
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


