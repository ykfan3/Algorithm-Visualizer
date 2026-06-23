<script setup lang="ts">
import type { AlgorithmDetail, ExecutionStep } from "../types/algorithm";

defineProps<{
  algorithm: AlgorithmDetail | null;
  step: ExecutionStep | null;
}>();
</script>

<template>
  <article class="source-panel panel">
    <div class="panel-title">
      <span>Code</span>
      <small>Read only</small>
    </div>
    <ol class="code-list source-code">
      <li
        v-for="(line, index) in algorithm?.code ?? []"
        :key="`${index}-${line}`"
        :class="{ active: step?.codeLine === index + 1 }"
      >
        {{ line }}
      </li>
    </ol>
  </article>
</template>
