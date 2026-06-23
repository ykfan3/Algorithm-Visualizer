<script setup lang="ts">
import type { ExecutionStep } from "../types/algorithm";

defineProps<{
  step: ExecutionStep | null;
}>();
</script>

<template>
  <article class="panel">
    <div class="panel-title">
      <span>Variables</span>
    </div>
    <div class="kv-list">
      <p v-if="!step" class="status-empty">Variables will appear after steps are generated.</p>
      <div v-for="(value, key) in step?.variables" v-else :key="key" class="kv-row">
        <strong>{{ key }}</strong>
        <span>{{ JSON.stringify(value) }}</span>
      </div>
    </div>
  </article>
</template>
