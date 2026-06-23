<script setup lang="ts">
import { computed } from "vue";
import type { ExecutionStep } from "../types/algorithm";

const props = defineProps<{
  step: ExecutionStep;
  steps: ExecutionStep[];
  currentIndex: number;
}>();

const historySteps = computed(() => props.steps.slice(0, props.currentIndex + 1));
</script>

<template>
  <div class="visual-description-wrap" tabindex="0" aria-label="Step history">
    <p class="visual-description">{{ step.description }}</p>

    <div class="step-history-popover">
      <div class="step-history-title">
        <strong>历史步骤</strong>
        <span>共 {{ historySteps.length }} 步</span>
      </div>
      <ol class="step-history-list">
        <li
          v-for="item in historySteps"
          :key="item.step"
          :class="{ active: item.step === step.step }"
        >
          <span>Step {{ item.step }}</span>
          <p>{{ item.description }}</p>
        </li>
      </ol>
    </div>
  </div>
</template>
