<script setup lang="ts">
import type { LearningReport } from "../api/algorithms";

const props = defineProps<{
  report: LearningReport | null;
  loading?: boolean;
  error?: string;
}>();
</script>

<template>
  <section class="learning-report-panel panel">
    <div class="panel-title compact-title">
      <span>学习反馈报告</span>
      <small v-if="props.report">正确率 {{ props.report.accuracy }}%</small>
    </div>

    <div class="learning-report-body">
      <p v-if="loading" class="history-empty">正在生成学习报告...</p>
      <p v-else-if="error" class="auth-error">{{ error }}</p>
      <p v-else-if="!report" class="history-empty">本次执行未产生学习报告。</p>
      <template v-else>
        <div class="learning-report-stats">
          <div><strong>{{ report.totalQuestions }}</strong><span>交互问题</span></div>
          <div><strong>{{ report.correctCount }}</strong><span>答对</span></div>
          <div><strong>{{ report.wrongCount }}</strong><span>答错</span></div>
          <div><strong>{{ report.accuracy }}%</strong><span>正确率</span></div>
        </div>

        <p class="learning-report-summary">{{ report.summary }}</p>

        <div class="learning-report-grid">
          <div>
            <strong>掌握较好</strong>
            <p>{{ report.strongPoints.length ? report.strongPoints.join("、") : "暂无" }}</p>
          </div>
          <div>
            <strong>薄弱知识点</strong>
            <p>{{ report.weakPoints.length ? report.weakPoints.join("、") : "暂无" }}</p>
          </div>
        </div>

        <div class="learning-suggestions">
          <strong>复习建议</strong>
          <ul>
            <li v-for="item in report.suggestions" :key="item">{{ item }}</li>
          </ul>
        </div>
      </template>
    </div>
  </section>
</template>
