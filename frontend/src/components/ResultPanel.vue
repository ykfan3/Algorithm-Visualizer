<script setup lang="ts">
import type { AlgorithmDetail, ExecutionStep } from "../types/algorithm";

defineProps<{
  algorithm: AlgorithmDetail | null;
  step: ExecutionStep | null;
}>();
</script>

<template>
  <article class="panel">
    <div class="panel-title">
      <span>Result</span>
    </div>
    <div class="result-panel">
      <p v-if="!step" class="status-empty">The final result will appear after execution.</p>
      <p v-else>{{ step.result }}</p>
      <p v-if="algorithm">Time: {{ algorithm.timeComplexity }}</p>
      <p v-if="algorithm">Space: {{ algorithm.spaceComplexity }}</p>
    </div>
  </article>
</template>
