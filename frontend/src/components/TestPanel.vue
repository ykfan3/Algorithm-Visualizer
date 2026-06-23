<script setup lang="ts">
import type { AlgorithmDetail, TestResult } from "../types/algorithm";

defineProps<{
  algorithm: AlgorithmDetail | null;
  results: Record<string, TestResult>;
}>();

const emit = defineEmits<{
  "load-test": [testId: string];
  "run-test": [testId: string];
}>();
</script>

<template>
  <article class="panel">
    <div class="panel-title">
      <span>Test Results</span>
    </div>
    <div class="tests-panel">
      <p v-if="!algorithm" class="status-empty">Waiting for algorithm information.</p>
      <div v-for="test in algorithm?.tests ?? []" v-else :key="test.id" class="test-row">
        <div>
          <strong>{{ test.id }} {{ test.title }}</strong>
          <span>Expected: {{ test.expected }}</span>
          <span
            v-if="results[test.id]"
            :class="results[test.id].passed ? 'test-pass' : 'test-fail'"
          >
            Actual: {{ results[test.id].actual }}
          </span>
        </div>
        <div class="test-actions">
          <button type="button" :disabled="!test.input" @click="emit('load-test', test.id)">
            Load
          </button>
          <button type="button" :disabled="!test.input" @click="emit('run-test', test.id)">
            Run
          </button>
        </div>
      </div>
    </div>
  </article>
</template>
