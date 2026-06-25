<script setup lang="ts">
import type { AlgorithmDetail, AlgorithmSummary } from "../types/algorithm";

const MIN_PLAY_INTERVAL = 300;
const MAX_PLAY_INTERVAL = 1800;

defineProps<{
  algorithms: AlgorithmSummary[];
  selectedId: string;
  isPlaying: boolean;
  playSpeed: number;
  canStep: boolean;
  algorithm: AlgorithmDetail | null;
  learningModeEnabled: boolean;
}>();

const emit = defineEmits<{
  select: [id: string];
  play: [];
  pause: [];
  prev: [];
  next: [];
  reset: [];
  speed: [value: number];
  toggleLearningMode: [];
}>();

function sliderValueFromSpeed(playSpeed: number) {
  return MIN_PLAY_INTERVAL + MAX_PLAY_INTERVAL - playSpeed;
}

function speedFromSlider(value: number) {
  return MIN_PLAY_INTERVAL + MAX_PLAY_INTERVAL - value;
}
</script>

<template>
  <section class="toolbar" aria-label="Top controls">
    <label class="field">
      <span>算法（Algorithm）</span>
      <select :value="selectedId" @change="emit('select', ($event.target as HTMLSelectElement).value)">
        <option v-for="algorithm in algorithms" :key="algorithm.id" :value="algorithm.id">
          {{ algorithm.name }}
          {{ algorithm.status === "planned" ? "（计划中）" : "" }}
        </option>
      </select>
    </label>

    <div v-if="algorithm" class="toolbar-algorithm-info">
      <strong>{{ algorithm.name }}</strong>
      <em>时间复杂度：{{ algorithm.timeComplexity }}，空间复杂度：{{ algorithm.spaceComplexity }}</em>
    </div>

    <label class="speed-control" title="Speed">
      <span>Speed</span>
      <input
        type="range"
        :min="MIN_PLAY_INTERVAL"
        :max="MAX_PLAY_INTERVAL"
        step="100"
        :value="sliderValueFromSpeed(playSpeed)"
        @input="emit('speed', speedFromSlider(Number(($event.target as HTMLInputElement).value)))"
      />
    </label>

    <div class="toolbar-actions">
      <button
        type="button"
        class="learning-mode-toggle"
        :class="{ active: learningModeEnabled }"
        :title="learningModeEnabled ? '关闭学习模式' : '开启学习模式'"
        :aria-pressed="learningModeEnabled"
        @click="emit('toggleLearningMode')"
      >
        <span class="learning-mode-dot" aria-hidden="true"></span>
        <span>学习模式 {{ learningModeEnabled ? "开" : "关" }}</span>
      </button>

      <button type="button" class="icon-button primary" title="Play" aria-label="Play" @click="emit('play')">
        <span aria-hidden="true">&#9654;</span>
      </button>
      <button
        type="button"
        class="icon-button"
        :disabled="!isPlaying"
        title="Pause"
        aria-label="Pause"
        @click="emit('pause')"
      >
        <span aria-hidden="true">&#10074;&#10074;</span>
      </button>
      <button
        type="button"
        class="icon-button"
        :disabled="!canStep"
        title="Previous Step"
        aria-label="Previous Step"
        @click="emit('prev')"
      >
        <span aria-hidden="true">&#8592;</span>
      </button>
      <button
        type="button"
        class="icon-button"
        :disabled="!canStep"
        title="Next Step"
        aria-label="Next Step"
        @click="emit('next')"
      >
        <span aria-hidden="true">&#8594;</span>
      </button>
      <button
        type="button"
        class="icon-button"
        :disabled="!canStep"
        title="Reset"
        aria-label="Reset"
        @click="emit('reset')"
      >
        <span aria-hidden="true">&#8635;</span>
      </button>
    </div>
  </section>
</template>
