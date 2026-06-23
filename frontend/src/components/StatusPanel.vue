<script setup lang="ts">
import type { AlgorithmDetail, ExecutionStep } from "../types/algorithm";

defineProps<{
  algorithm: AlgorithmDetail | null;
  step: ExecutionStep | null;
}>();

function formatValue(value: unknown) {
  if (typeof value === "string") return value;
  return JSON.stringify(value);
}
</script>

<template>
  <section class="status-panel panel" aria-label="Status">
    <div class="panel-title">
      <span>Status</span>
      <small v-if="step">Step {{ step.step }}</small>
    </div>

    <div class="status-layout">
      <div class="status-main">
        <strong>Step Description</strong>
        <p v-if="step">{{ step.description }}</p>
        <p v-else class="status-empty">步骤说明将在这里显示。</p>
      </div>

      <div class="status-vars">
        <strong>Variables</strong>
        <div v-if="step" class="inline-vars">
          <span v-for="(value, key) in step.variables" :key="key">
            {{ key }}: {{ formatValue(value) }}
          </span>
        </div>
        <p v-else class="status-empty">暂无变量。</p>
      </div>

      <div class="status-result">
        <strong>Result</strong>
        <p>{{ step?.result ?? "等待执行" }}</p>
      </div>
    </div>
  </section>
</template>
