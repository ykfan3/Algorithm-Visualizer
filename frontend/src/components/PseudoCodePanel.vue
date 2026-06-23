<script setup lang="ts">
import type { AlgorithmDetail, ExecutionStep } from "../types/algorithm";

defineProps<{
  algorithm: AlgorithmDetail | null;
  step: ExecutionStep | null;
}>();
</script>

<template>
  <article class="pseudo-panel panel">
    <div class="panel-title">
      <span>Pseudocode</span>
    </div>
    <ol class="code-list">
      <li
        v-for="(line, index) in algorithm?.pseudoCode ?? []"
        :key="`${index}-${line}`"
        :class="{ active: step?.pseudoLine === index + 1 }"
      >
        {{ line }}
      </li>
    </ol>
  </article>
</template>
