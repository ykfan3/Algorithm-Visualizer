<script setup lang="ts">
/**
 * 交互式学习问题面板。
 *
 * 当学习模式开启，并且当前 step 带有 question 字段时，系统暂停自动播放并展示问题。
 * 用户提交答案后，系统判断正确性、显示解释，并通过后端保存学习记录。
 * 该功能由组长整合，并结合各算法负责人提供的关键步骤进行人工筛选。
 */
import { computed, ref, watch } from "vue";
import { askAi, type LearningRecord } from "../api/algorithms";
import type { AlgorithmDetail, ExecutionStep, StepQuestion } from "../types/algorithm";

const props = defineProps<{
  algorithm: AlgorithmDetail | null;
  step: ExecutionStep | null;
  stepIndex: number;
  question: StepQuestion;
  answer?: LearningRecord;
}>();

const emit = defineEmits<{
  submit: [answer: string];
  continue: [];
}>();

const selectedAnswer = ref("");
const aiExplanation = ref("");
const aiError = ref("");
const isAiLoading = ref(false);

const isAnswered = computed(() => Boolean(props.answer));
const isCorrect = computed(() => Boolean(props.answer?.isCorrect));
const userAnswer = computed(() => props.answer?.userAnswer ?? selectedAnswer.value);

watch(
  () => props.question.id,
  () => {
    selectedAnswer.value = props.answer?.userAnswer ?? "";
    aiExplanation.value = "";
    aiError.value = "";
  },
  { immediate: true }
);

function submitAnswer() {
  if (!selectedAnswer.value || isAnswered.value) return;
  emit("submit", selectedAnswer.value);
}

async function askAiToExplain() {
  if (!props.algorithm || !props.step || !props.answer || isAiLoading.value) return;
  isAiLoading.value = true;
  aiError.value = "";
  aiExplanation.value = "";
  try {
    const response = await askAi({
      algorithmId: props.algorithm.id,
      algorithmName: props.algorithm.name,
      currentStep: {
        step: props.step.step,
        type: props.step.type,
        description: props.step.description,
        variables: props.step.variables,
        resultStatus: props.step.resultStatus,
        result: props.step.result,
      },
      question: `请解释为什么用户的答案是错误的，并结合当前算法步骤说明正确思路。题目：${props.question.title}。用户答案：${props.answer.userAnswer}。正确答案：${props.answer.correctAnswer}。知识点：${props.answer.knowledgePoint}。`,
    });
    aiExplanation.value = response.answer;
  } catch (error) {
    aiError.value = error instanceof Error ? error.message : "AI 解释请求失败。";
  } finally {
    isAiLoading.value = false;
  }
}
</script>

<template>
  <aside class="learning-question-panel panel" aria-live="polite">
    <div class="learning-panel-head">
      <div>
        <span>交互学习</span>
        <strong>Question</strong>
      </div>
      <small>Step {{ stepIndex + 1 }}</small>
    </div>

    <div class="learning-question-body">
      <p class="learning-knowledge">知识点：{{ question.knowledgePoint }}</p>
      <h3>{{ question.title }}</h3>

      <div class="learning-options">
        <label
          v-for="option in question.options"
          :key="option"
          class="learning-option"
          :class="{
            selected: userAnswer === option,
            correct: isAnswered && option === question.answer,
            wrong: isAnswered && userAnswer === option && option !== question.answer
          }"
        >
          <input v-model="selectedAnswer" type="radio" :value="option" :disabled="isAnswered" />
          <span>{{ option }}</span>
        </label>
      </div>

      <div v-if="isAnswered" class="learning-result" :class="{ correct: isCorrect, wrong: !isCorrect }">
        <strong>{{ isCorrect ? "回答正确" : "回答错误" }}</strong>
        <p>你的答案：{{ answer?.userAnswer }}</p>
        <p>正确答案：{{ answer?.correctAnswer }}</p>
        <p>{{ answer?.explanation }}</p>
      </div>

      <div v-if="aiError" class="learning-ai-error">{{ aiError }}</div>
      <div v-if="aiExplanation" class="learning-ai-answer">{{ aiExplanation }}</div>
    </div>

    <div class="learning-actions">
      <button type="button" class="apply-input" :disabled="!selectedAnswer || isAnswered" @click="submitAnswer">
        Submit
      </button>
      <button v-if="isAnswered && !isCorrect" type="button" class="secondary-input" :disabled="isAiLoading" @click="askAiToExplain">
        {{ isAiLoading ? "Thinking" : "Ask AI to Explain" }}
      </button>
      <button type="button" class="secondary-input" :disabled="!isAnswered" @click="emit('continue')">
        Continue
      </button>
    </div>
  </aside>
</template>
