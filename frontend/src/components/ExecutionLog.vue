<script setup lang="ts">
import type { ExecutionStep } from "../types/algorithm";

const props = defineProps<{
  steps: ExecutionStep[];
  currentIndex: number;
}>();
</script>

<template>
  <article class="panel">
    <div class="panel-title">
      <span>Execution Log</span>
    </div>
    <div class="log-panel">
      <p v-if="!props.steps.length" class="status-empty">Execution log will appear after steps are generated.</p>
      <p
        v-for="step in props.steps.slice(0, props.currentIndex + 1)"
        v-else
        :key="step.step"
        class="log-item"
      >
        Step {{ step.step }}: {{ step.description }}
      </p>
    </div>
  </article>
</template>
