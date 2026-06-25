<script setup lang="ts">
import type { LearningRecord } from "../api/algorithms";

const props = defineProps<{
  records: LearningRecord[];
  formatTime: (value: string) => string;
}>();
</script>

<template>
  <div class="history-list">
    <p v-if="!records.length" class="history-empty">暂无学习记录。</p>
    <article v-for="record in records" :key="record.id" class="history-item learning-history-item">
      <div class="history-item-head">
        <strong>{{ record.algorithmId }}</strong>
        <span>{{ formatTime(record.createdAt) }}</span>
      </div>
      <p>问题：{{ record.question }}</p>
      <p>你的答案：{{ record.userAnswer }}</p>
      <p>正确答案：{{ record.correctAnswer }}</p>
      <p>
        结果：
        <span :class="record.isCorrect ? 'learning-correct-text' : 'learning-wrong-text'">
          {{ record.isCorrect ? "正确" : "错误" }}
        </span>
      </p>
      <p>知识点：{{ record.knowledgePoint }}</p>
      <details>
        <summary>查看解释</summary>
        <p>{{ record.explanation }}</p>
      </details>
    </article>
  </div>
</template>
