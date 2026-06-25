<script setup lang="ts">
import { computed, onBeforeUnmount, onMounted, ref, watch } from "vue";
import { clearAuthToken, fetchAiChatRecords, fetchAlgorithm, fetchAlgorithms, fetchExecutionRecords, fetchLearningRecords, fetchMe, generateLearningReport, generateSteps, login as loginRequest, logout as logoutRequest, randomInput, register as registerRequest, saveLearningAnswer, setAuthToken } from "./api/algorithms";
import CodeTabsPanel from "./components/CodeTabsPanel.vue";
import LearningQuestionPanel from "./components/LearningQuestionPanel.vue";
import LearningRecordsPanel from "./components/LearningRecordsPanel.vue";
import LearningReportPanel from "./components/LearningReportPanel.vue";
import WorkspaceToolbar from "./components/WorkspaceToolbar.vue";
import VisualizerPanel from "./visualizers/VisualizerPanel.vue";
import type { AlgorithmDetail, AlgorithmSummary, ExecutionStep } from "./types/algorithm";
import type { AiChatRecord, ExecutionRecord, LearningRecord, LearningReport, UserProfile } from "./api/algorithms";

/**
 * 前端主应用组件。
 *
 * 该组件负责维护当前登录用户、当前算法、输入数据、执行步骤 steps、当前步骤索引、
 * 播放状态、学习模式和历史记录弹窗等全局状态。
 *
 * 前端不重新计算算法逻辑，而是根据后端返回的 steps 渲染页面。
 * 这样可以保证播放、暂停、上一步、下一步和重置等控制逻辑在不同算法之间复用。
 *
 * 该部分由组长于凯帆负责整合，开发过程中曾借助 Codex 辅助整理状态和交互流程，
 * 最终由小组结合实际运行效果进行了人工调整和联调。
 */const algorithms = ref<AlgorithmSummary[]>([]);
const selectedAlgorithmId = ref("binary-search");
const selectedAlgorithm = ref<AlgorithmDetail | null>(null);
const inputText = ref("");
const steps = ref<ExecutionStep[]>([]);
const currentStepIndex = ref(0);
const isPlaying = ref(false);
const playSpeed = ref(900);
const errorMessage = ref("");
const currentUser = ref<UserProfile | null>(null);
const showAuthDialog = ref(true);
const authMode = ref<"login" | "register">("login");
const authUsername = ref("admin");
const authPassword = ref("123456");
const authError = ref("");
const isAuthLoading = ref(false);
const showHistoryDialog = ref(false);
const historyTab = ref<"executions" | "ai" | "learning">("executions");
const executionRecords = ref<ExecutionRecord[]>([]);
const aiChatRecords = ref<AiChatRecord[]>([]);
const learningRecords = ref<LearningRecord[]>([]);
const historyError = ref("");
const isHistoryLoading = ref(false);
const isAuthRequired = computed(() => !currentUser.value);
const currentExecutionRecordId = ref<number | null>(null);
const learningAnswers = ref<LearningRecord[]>([]);
const learningReport = ref<LearningReport | null>(null);
const isLearningReportLoading = ref(false);
const learningReportError = ref("");
const showLearningQuestion = ref(false);
const resumeAfterLearning = ref(false);
const isLearningModeEnabled = ref(localStorage.getItem("algorithm_vision_learning_mode") !== "off");
let timer: number | null = null;

const currentStep = computed(() => steps.value[currentStepIndex.value] ?? null);
const currentQuestion = computed(() => currentStep.value?.question ?? null);
const currentLearningAnswer = computed(() => {
  const question = currentQuestion.value;
  if (!question) return undefined;
  return learningAnswers.value.find((item) => item.questionId === question.id && item.stepIndex === currentStepIndex.value);
});
const canStep = computed(() => steps.value.length > 0);

function inputMatchesStepShape(input: unknown, step: ExecutionStep | null) {
  if (!step) return false;
  if (
    (selectedAlgorithmId.value === "dijkstra" || selectedAlgorithmId.value === "maze") &&
    typeof input === "object" &&
    input !== null &&
    ("rows" in input || "grid" in input)
  ) {
    return step.data.mode === (selectedAlgorithmId.value === "maze" ? "maze" : "grid");
  }
  return true;
}

function formatInput(input: unknown) {
  return JSON.stringify(input, null, 2);
}

function parseInput() {
  try {
    return JSON.parse(inputText.value);
  } catch {
    throw new Error("Input must be valid JSON.");
  }
}

function stopPlaying() {
  isPlaying.value = false;
  if (timer !== null) {
    window.clearInterval(timer);
    timer = null;
  }
}
function resetLearningSession() {
  currentExecutionRecordId.value = null;
  learningAnswers.value = [];
  learningReport.value = null;
  learningReportError.value = "";
  isLearningReportLoading.value = false;
  showLearningQuestion.value = false;
  resumeAfterLearning.value = false;
}

function clearCurrentLearningProgress() {
  learningAnswers.value = [];
  learningReport.value = null;
  learningReportError.value = "";
  showLearningQuestion.value = false;
  resumeAfterLearning.value = false;
}

function handleStepLearningGate() {
  if (!isLearningModeEnabled.value) {
    showLearningQuestion.value = false;
    resumeAfterLearning.value = false;
    return;
  }

  const question = currentQuestion.value;
  if (!question) {
    showLearningQuestion.value = false;
    return;
  }

  const answered = Boolean(currentLearningAnswer.value);
  if (answered) {
    if (!isPlaying.value) {
      showLearningQuestion.value = true;
    }
    return;
  }

  resumeAfterLearning.value = isPlaying.value;
  stopPlaying();
  showLearningQuestion.value = true;
}

async function submitLearningAnswer(userAnswer: string) {
  const question = currentQuestion.value;
  if (!question || !selectedAlgorithm.value) return;
  if (currentLearningAnswer.value) return;

  const payload = {
    executionRecordId: currentExecutionRecordId.value,
    algorithmId: selectedAlgorithm.value.id,
    stepIndex: currentStepIndex.value,
    questionId: question.id,
    question: question.title,
    userAnswer,
    correctAnswer: question.answer,
    isCorrect: userAnswer === question.answer,
    explanation: question.explanation,
    knowledgePoint: question.knowledgePoint,
  };

  try {
    const response = await saveLearningAnswer(payload);
    learningAnswers.value = [
      ...learningAnswers.value,
      {
        ...payload,
        id: response.recordId,
        createdAt: new Date().toISOString(),
      },
    ];
  } catch (error) {
    errorMessage.value = error instanceof Error ? error.message : "学习记录保存失败。";
  }
}

async function loadLearningReport() {
  if (
    (!isLearningModeEnabled.value && !learningAnswers.value.length) ||
    !currentExecutionRecordId.value ||
    isLearningReportLoading.value
  ) {
    return;
  }
  isLearningReportLoading.value = true;
  learningReportError.value = "";
  try {
    learningReport.value = await generateLearningReport(currentExecutionRecordId.value);
  } catch (error) {
    learningReportError.value = error instanceof Error ? error.message : "学习报告生成失败。";
  } finally {
    isLearningReportLoading.value = false;
  }
}

function continueLearningPlayback() {
  showLearningQuestion.value = false;
  if (currentStep.value?.isFinished) {
    void loadLearningReport();
    return;
  }
  if (resumeAfterLearning.value) {
    resumeAfterLearning.value = false;
    void startPlaying();
  }
}

function toggleLearningMode() {
  const nextValue = !isLearningModeEnabled.value;
  isLearningModeEnabled.value = nextValue;
  localStorage.setItem("algorithm_vision_learning_mode", nextValue ? "on" : "off");

  if (!nextValue) {
    const shouldResume = resumeAfterLearning.value;
    showLearningQuestion.value = false;
    resumeAfterLearning.value = false;
    if (shouldResume) {
      void startPlaying();
    }
    return;
  }

  handleStepLearningGate();
}



function formatRecordTime(value: string) {
  if (!value) return "";
  return value.replace("T", " ").slice(0, 19);
}

function compactText(value: string | undefined, limit = 120) {
  if (!value) return "无";
  const normalized = value.replace(/\s+/g, " ").trim();
  return normalized.length > limit ? normalized.slice(0, limit) + "..." : normalized;
}

function escapeHtml(value: string) {
  return value.replace(/[&<>"']/g, (char) => {
    const entities: Record<string, string> = {
      "&": "&amp;",
      "<": "&lt;",
      ">": "&gt;",
      "\"": "&quot;",
      "'": "&#39;",
    };
    return entities[char] ?? char;
  });
}

function renderInlineMarkdown(value: string) {
  return value
    .replace(new RegExp("\\x60([^\\x60]+)\\x60", "g"), "<code>$1</code>")
    .replace(/\*\*([^*]+)\*\*/g, "<strong>$1</strong>")
    .replace(/\*([^*]+)\*/g, "<em>$1</em>");
}

function renderMarkdown(source: string | undefined) {
  if (!source?.trim()) return "<p>\u65e0</p>";

  const codeBlocks: string[] = [];
  const escaped = escapeHtml(source).replace(new RegExp("\\x60\\x60\\x60([\\s\\S]*?)\\x60\\x60\\x60", "g"), (_, code: string) => {
    const index = codeBlocks.length;
    codeBlocks.push("<pre><code>" + code.trim() + "</code></pre>");
    return "\n@@CODE_BLOCK_" + index + "@@\n";
  });

  const lines = escaped.split(/\r?\n/);
  const html: string[] = [];
  let listTag: "ul" | "ol" | null = null;

  function closeList() {
    if (listTag) {
      html.push("</" + listTag + ">");
      listTag = null;
    }
  }

  for (const rawLine of lines) {
    const line = rawLine.trim();
    if (!line) {
      closeList();
      continue;
    }

    const codeMatch = line.match(/^@@CODE_BLOCK_(\d+)@@$/);
    if (codeMatch) {
      closeList();
      html.push(codeBlocks[Number(codeMatch[1])] ?? "");
      continue;
    }

    const heading = line.match(/^(#{1,3})\s+(.+)$/);
    if (heading) {
      closeList();
      const level = heading[1].length + 2;
      html.push("<h" + level + ">" + renderInlineMarkdown(heading[2]) + "</h" + level + ">");
      continue;
    }

    const ordered = line.match(/^\d+\.\s+(.+)$/);
    if (ordered) {
      if (listTag !== "ol") {
        closeList();
        listTag = "ol";
        html.push("<ol>");
      }
      html.push("<li>" + renderInlineMarkdown(ordered[1]) + "</li>");
      continue;
    }

    const unordered = line.match(/^[-*]\s+(.+)$/);
    if (unordered) {
      if (listTag !== "ul") {
        closeList();
        listTag = "ul";
        html.push("<ul>");
      }
      html.push("<li>" + renderInlineMarkdown(unordered[1]) + "</li>");
      continue;
    }

    closeList();
    html.push("<p>" + renderInlineMarkdown(line) + "</p>");
  }

  closeList();
  return html.join("");
}

function previewJson(value: string | undefined) {
  if (!value) return "无";
  try {
    return JSON.stringify(JSON.parse(value), null, 2);
  } catch {
    return value;
  }
}

async function loadHistoryRecords() {
  if (!currentUser.value) return;
  historyError.value = "";
  isHistoryLoading.value = true;
  try {
    const [executions, chats, learning] = await Promise.all([fetchExecutionRecords(), fetchAiChatRecords(), fetchLearningRecords()]);
    executionRecords.value = executions.items;
    aiChatRecords.value = chats.items;
    learningRecords.value = learning.items;
  } catch (error) {
    historyError.value = error instanceof Error ? error.message : "历史记录加载失败。";
  } finally {
    isHistoryLoading.value = false;
  }
}

async function openHistoryDialog(tab: "executions" | "ai" | "learning" = "executions") {
  historyTab.value = tab;
  showHistoryDialog.value = true;
  await loadHistoryRecords();
}

function closeHistoryDialog() {
  showHistoryDialog.value = false;
  historyError.value = "";
}

function openAuthDialog(mode: "login" | "register") {
  authMode.value = mode;
  authError.value = "";
  showAuthDialog.value = true;
}

function closeAuthDialog() {
  if (isAuthRequired.value) return;
  showAuthDialog.value = false;
  authError.value = "";
  authPassword.value = "";
}

async function loadCurrentUser() {
  if (!localStorage.getItem("algorithm_vision_auth_token")) return;
  try {
    const response = await fetchMe();
    currentUser.value = response.user;
  } catch {
    clearAuthToken();
    currentUser.value = null;
    showAuthDialog.value = true;
  }
}

async function handleAuthSubmit() {
  authError.value = "";
  isAuthLoading.value = true;
  try {
    const request = authMode.value === "login" ? loginRequest : registerRequest;
    const response = await request(authUsername.value, authPassword.value);
    setAuthToken(response.token);
    currentUser.value = response.user;
    closeAuthDialog();
  } catch (error) {
    authError.value = error instanceof Error ? error.message : "认证失败。";
  } finally {
    isAuthLoading.value = false;
  }
}

async function handleLogout() {
  try {
    await logoutRequest();
  } catch {
    // Local logout should still clear the browser token if the backend is unavailable.
  }
  clearAuthToken();
  currentUser.value = null;
  showHistoryDialog.value = false;
  executionRecords.value = [];
  aiChatRecords.value = [];
  learningRecords.value = [];
  resetLearningSession();
  authMode.value = "login";
  authUsername.value = "admin";
  authPassword.value = "123456";
  showAuthDialog.value = true;
}

async function loadAlgorithm(id: string) {
  stopPlaying();
  errorMessage.value = "";
  selectedAlgorithmId.value = id;
  selectedAlgorithm.value = await fetchAlgorithm(id);
  inputText.value = formatInput(selectedAlgorithm.value.defaultInput);
  steps.value = [];
  currentStepIndex.value = 0;
  resetLearningSession();
  await handleGenerateSteps();
}

async function handleGenerateSteps() {
  if (!selectedAlgorithm.value) return;

  stopPlaying();
  errorMessage.value = "";
  try {
    const parsedInput = parseInput();
    const response = await generateSteps(selectedAlgorithm.value.id, parsedInput);
    currentExecutionRecordId.value = response.executionRecordId ?? null;
    learningAnswers.value = [];
    learningReport.value = null;
    learningReportError.value = "";
    showLearningQuestion.value = false;
    steps.value = response.steps;
    currentStepIndex.value = 0;
  } catch (error) {
    steps.value = [];
    currentStepIndex.value = 0;
    resetLearningSession();
    errorMessage.value = error instanceof Error ? error.message : "Failed to generate execution steps.";
  }
}

async function handleRandomInput() {
  if (!selectedAlgorithm.value) return;

  stopPlaying();
  errorMessage.value = "";
  try {
    const response = await randomInput(selectedAlgorithm.value.id);
    inputText.value = formatInput(response.input);
    await handleGenerateSteps();
  } catch (error) {
    steps.value = [];
    currentStepIndex.value = 0;
    errorMessage.value = error instanceof Error ? error.message : "Failed to generate random input.";
  }
}

function nextStep() {
  if (!steps.value.length) return;
  currentStepIndex.value = Math.min(currentStepIndex.value + 1, steps.value.length - 1);
}

function prevStep() {
  if (!steps.value.length) return;
  currentStepIndex.value = Math.max(currentStepIndex.value - 1, 0);
}

function reset() {
  stopPlaying();
  currentStepIndex.value = 0;
  clearCurrentLearningProgress();
}

function updateInputText(value: string) {
  inputText.value = value;
  stopPlaying();
  steps.value = [];
  currentStepIndex.value = 0;
  errorMessage.value = "";
  resetLearningSession();
}

async function refreshIfStepShapeChanged() {
  if (!selectedAlgorithm.value || !steps.value.length) return;
  try {
    const parsedInput = parseInput();
    if (!inputMatchesStepShape(parsedInput, currentStep.value)) {
      await handleGenerateSteps();
    }
  } catch {
    // Existing validation path will surface parse errors when the user applies input.
  }
}

async function startPlaying() {
  if (!steps.value.length) {
    await handleGenerateSteps();
  }
  if (!steps.value.length) return;

  if (isLearningModeEnabled.value && currentQuestion.value && !currentLearningAnswer.value) {
    showLearningQuestion.value = true;
    return;
  }

  stopPlaying();
  isPlaying.value = true;
  timer = window.setInterval(() => {
    if (currentStepIndex.value >= steps.value.length - 1) {
      stopPlaying();
      return;
    }
    nextStep();
  }, playSpeed.value);
}

function updateSpeed(value: number) {
  playSpeed.value = value;
  if (isPlaying.value) {
    void startPlaying();
  }
}


watch(currentStep, (step) => {
  handleStepLearningGate();
  if (step?.isFinished) {
    void loadLearningReport();
  }
});
onMounted(async () => {
  try {
    await loadCurrentUser();
    if (!currentUser.value) {
      showAuthDialog.value = true;
    }
    algorithms.value = await fetchAlgorithms();
    await loadAlgorithm(selectedAlgorithmId.value);
    await refreshIfStepShapeChanged();
  } catch (error) {
    errorMessage.value =
      error instanceof Error ? error.message : "Cannot connect to the backend service.";
  }
});

onBeforeUnmount(stopPlaying);
</script>

<template>
  <div class="app-shell">
    <header class="app-header">
      <span class="breathing-light" aria-hidden="true"></span>
      <div>
        <p class="eyebrow">Algorithm Process Visualization</p>
      </div>
      <div class="account-area">
        <template v-if="currentUser">
          <span class="account-name">{{ currentUser.username }}</span>
          <button type="button" class="account-button" @click="openHistoryDialog()">历史记录</button>
          <button type="button" class="account-button" @click="handleLogout">退出</button>
        </template>
      </div>
    </header>

    <main v-if="currentUser" class="workspace">
      <WorkspaceToolbar
        :algorithms="algorithms"
        :selected-id="selectedAlgorithmId"
        :is-playing="isPlaying"
        :play-speed="playSpeed"
        :can-step="canStep"
        :algorithm="selectedAlgorithm"
        :learning-mode-enabled="isLearningModeEnabled"
        @select="loadAlgorithm"
        @play="startPlaying"
        @pause="stopPlaying"
        @prev="prevStep"
        @next="nextStep"
        @reset="reset"
        @speed="updateSpeed"
        @toggle-learning-mode="toggleLearningMode"
      />

      <p v-if="errorMessage" class="error-banner">{{ errorMessage }}</p>

      <section class="workspace-grid" aria-label="Workspace">
        <article class="visual-panel panel">
          <div class="panel-title">
            <span>Visualization</span>
            <small>Step {{ steps.length ? currentStepIndex + 1 : 0 }} / {{ steps.length }}</small>
          </div>
          <VisualizerPanel
            :algorithm="selectedAlgorithm"
            :step="currentStep"
            :steps="steps"
            :current-step-index="currentStepIndex"
          />
        </article>

        <CodeTabsPanel
          :algorithm="selectedAlgorithm"
          :step="currentStep"
          :input-text="inputText"
          @update:input-text="updateInputText"
          @submit-input="handleGenerateSteps"
          @random-input="handleRandomInput"
        />
      </section>

      <LearningReportPanel
        v-if="(isLearningModeEnabled || learningAnswers.length > 0) && (currentStep?.isFinished || learningReport || isLearningReportLoading || learningReportError)"
        :report="learningReport"
        :loading="isLearningReportLoading"
        :error="learningReportError"
      />

      <LearningQuestionPanel
        v-if="showLearningQuestion && currentQuestion"
        :algorithm="selectedAlgorithm"
        :step="currentStep"
        :step-index="currentStepIndex"
        :question="currentQuestion"
        :answer="currentLearningAnswer"
        @submit="submitLearningAnswer"
        @continue="continueLearningPlayback"
      />

    </main>


    <div v-if="showHistoryDialog" class="history-dialog-backdrop" @click.self="closeHistoryDialog">
      <section class="history-dialog" role="dialog" aria-modal="true" aria-labelledby="history-dialog-title">
        <div class="history-dialog-head">
          <div>
            <strong id="history-dialog-title">历史记录</strong>
            <span>查看当前账号保存的算法执行、AI 问答和学习记录</span>
          </div>
          <button type="button" class="auth-close" title="关闭" @click="closeHistoryDialog">X</button>
        </div>

        <div class="history-tabs">
          <button type="button" :class="{ active: historyTab === 'executions' }" @click="historyTab = 'executions'">
            执行记录
          </button>
          <button type="button" :class="{ active: historyTab === 'ai' }" @click="historyTab = 'ai'">
            AI 问答
          </button>
          <button type="button" :class="{ active: historyTab === 'learning' }" @click="historyTab = 'learning'">
            学习记录
          </button>
          <button type="button" class="history-refresh" :disabled="isHistoryLoading" @click="loadHistoryRecords">
            刷新
          </button>
        </div>

        <div class="history-body">
          <p v-if="historyError" class="auth-error">{{ historyError }}</p>
          <p v-else-if="isHistoryLoading" class="history-empty">正在加载历史记录...</p>

          <div v-else-if="historyTab === 'executions'" class="history-list">
            <p v-if="!executionRecords.length" class="history-empty">暂无算法执行记录。</p>
            <article v-for="record in executionRecords" :key="record.id" class="history-item">
              <div class="history-item-head">
                <strong>{{ record.algorithmId }}</strong>
                <span>{{ formatRecordTime(record.createdAt) }}</span>
              </div>
              <p>步骤数：{{ record.stepCount }}</p>
              <p>最终结果：{{ compactText(record.finalResult) }}</p>
              <details>
                <summary>查看输入数据</summary>
                <pre>{{ previewJson(record.inputJson) }}</pre>
              </details>
            </article>
          </div>

          <div v-else-if="historyTab === 'ai'" class="history-list">
            <p v-if="!aiChatRecords.length" class="history-empty">暂无 AI 问答记录。</p>
            <article v-for="record in aiChatRecords" :key="record.id" class="history-item">
              <div class="history-item-head">
                <strong>{{ record.algorithmId || '未关联算法' }}</strong>
                <span>{{ formatRecordTime(record.createdAt) }}</span>
              </div>
              <p>问题：{{ compactText(record.question, 180) }}</p>
              <div class="history-answer-label">回答：</div>
              <div class="history-answer markdown-body" v-html="renderMarkdown(record.answer)"></div>
              <details>
                <summary>查看当前步骤上下文</summary>
                <pre>{{ previewJson(record.currentStepJson) }}</pre>
              </details>
            </article>
          </div>

          <LearningRecordsPanel v-else :records="learningRecords" :format-time="formatRecordTime" />
        </div>
      </section>
    </div>

    <div v-if="showAuthDialog" class="auth-dialog-backdrop auth-gate" @click.self="closeAuthDialog">
      <section class="auth-dialog" role="dialog" aria-modal="true" aria-labelledby="auth-dialog-title">
        <div class="auth-dialog-head">
          <div>
            <strong id="auth-dialog-title">{{ authMode === "login" ? "用户登录" : "用户注册" }}</strong>
            <span>请先登录后使用算法可视化工作台</span>
          </div>
          <button v-if="!isAuthRequired" type="button" class="auth-close" title="关闭" @click="closeAuthDialog">X</button>
        </div>

        <form class="auth-form" @submit.prevent="handleAuthSubmit">
          <label>
            <span>用户名</span>
            <input v-model="authUsername" type="text" autocomplete="username" placeholder="admin" />
          </label>
          <label>
            <span>密码</span>
            <input v-model="authPassword" type="password" autocomplete="current-password" placeholder="123456" />
          </label>
          <p class="auth-default-tip">默认账号：admin，密码：123456</p>
          <p v-if="authError" class="auth-error">{{ authError }}</p>
          <button type="submit" class="auth-submit" :disabled="isAuthLoading">
            {{ isAuthLoading ? "处理中" : authMode === "login" ? "登录" : "注册" }}
          </button>
          <button
            type="button"
            class="auth-switch"
            @click="authMode = authMode === 'login' ? 'register' : 'login'; authError = ''"
          >
            {{ authMode === "login" ? "没有账号？去注册" : "已有账号？去登录" }}
          </button>
        </form>
      </section>
    </div>
  </div>
</template>
