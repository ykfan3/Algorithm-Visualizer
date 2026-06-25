<script setup lang="ts">
/**
 * 代码联动面板。
 *
 * 系统同时展示 Pseudocode 和 Code 两类文本。当前步骤中的 pseudoLine 和 codeLine 字段
 * 用于定位高亮行，帮助用户建立“算法思想 - 代码实现 - 可视化状态”之间的对应关系。
 * 输入区和测试用例也集中在此组件中，便于用户生成新的 steps。
 */
import { computed, nextTick, ref, watch } from "vue";
import { askAi } from "../api/algorithms";
import type { AlgorithmDetail, ExecutionStep } from "../types/algorithm";

const props = defineProps<{
  algorithm: AlgorithmDetail | null;
  step: ExecutionStep | null;
  inputText: string;
}>();

const emit = defineEmits<{
  "update:inputText": [value: string];
  submitInput: [];
  randomInput: [];
}>();

const activeTab = ref<"pseudo" | "source">("pseudo");
const showAiBox = ref(false);
const aiQuestion = ref("");
const aiAnswer = ref("");
const aiError = ref("");
const isAiLoading = ref(false);
const selectedTestId = ref("");
const aiAnswerHtml = computed(() => renderMarkdown(aiAnswer.value));
const isBinarySearch = computed(() => props.algorithm?.id === "binary-search");
const isQuickSort = computed(() => props.algorithm?.id === "quick-sort");
const isBubbleSort = computed(() => props.algorithm?.id === "bubble-sort");
const isArraySort = computed(() => isQuickSort.value || isBubbleSort.value);
const arraySortHelp = computed(() =>
  isBubbleSort.value
    ? "请输入待排序数组，元素用英文逗号分隔。系统会展示相邻元素比较、交换和尾部有序区间。"
    : "请输入待排序数组，元素用英文逗号分隔。系统会展示 pivot、左右指针、交换和递归分区过程。"
);
const arraySortPlaceholder = computed(() => (isBubbleSort.value ? "5, 1, 4, 2, 8, 3" : "6, 3, 8, 2, 5, 9, 1"));
const isDijkstra = computed(() => props.algorithm?.id === "dijkstra");
const isMaze = computed(() => props.algorithm?.id === "maze");
const testCases = computed(() => (props.algorithm?.tests ?? []).filter((test) => test.input !== undefined));

const arrayInputText = computed(() => {
  try {
    const parsed = JSON.parse(props.inputText) as { array?: unknown };
    return Array.isArray(parsed.array) ? parsed.array.join(", ") : "";
  } catch {
    return "";
  }
});

const binaryTargetText = computed(() => {
  try {
    const parsed = JSON.parse(props.inputText) as { target?: unknown };
    return parsed.target === undefined || parsed.target === null ? "" : String(parsed.target);
  } catch {
    return "";
  }
});

watch(
  () => props.algorithm?.id,
  () => {
    selectedTestId.value = "";
  }
);

const gridInput = computed(() => {
  try {
    const parsed = JSON.parse(props.inputText) as {
      rows?: unknown;
      cols?: unknown;
      start?: unknown;
      end?: unknown;
      target?: unknown;
      walls?: unknown;
      strategy?: unknown;
      grid?: unknown;
    };
    const start = Array.isArray(parsed.start) ? parsed.start.join(", ") : "";
    const targetValue = parsed.target ?? parsed.end;
    const end = Array.isArray(targetValue) ? targetValue.join(", ") : "";
    const walls = Array.isArray(parsed.walls)
      ? parsed.walls
          .filter((cell): cell is unknown[] => Array.isArray(cell))
          .map((cell) => cell.join(", "))
          .join("; ")
      : "";
    const grid = Array.isArray(parsed.grid) ? JSON.stringify(parsed.grid) : "";
    const gridRows = Array.isArray(parsed.grid) ? parsed.grid.length : parsed.rows;
    const gridCols =
      Array.isArray(parsed.grid) && Array.isArray(parsed.grid[0]) ? parsed.grid[0].length : parsed.cols;

    return {
      rowsText: gridRows === undefined || gridRows === null ? "" : String(gridRows),
      colsText: gridCols === undefined || gridCols === null ? "" : String(gridCols),
      startText: start,
      endText: end,
      wallsText: walls,
      strategyText: typeof parsed.strategy === "string" ? parsed.strategy : "dfs",
      gridText: grid,
    };
  } catch {
    return {
      rowsText: "",
      colsText: "",
      startText: "",
      endText: "",
      wallsText: "",
      strategyText: "dfs",
      gridText: "",
    };
  }
});

function parseNumberLike(value: string) {
  const trimmed = value.trim();
  if (!trimmed) return "";
  const numeric = Number(trimmed);
  return Number.isNaN(numeric) ? trimmed : numeric;
}

function parseIntLike(value: string) {
  const numeric = Number(value.trim());
  return Number.isInteger(numeric) ? numeric : 0;
}

function parseCellText(value: string) {
  const parts = value
    .split(",")
    .map((part) => part.trim())
    .filter(Boolean);
  return [parseIntLike(parts[0] ?? ""), parseIntLike(parts[1] ?? "")];
}

function parseWallsText(value: string) {
  return value
    .split(/[;\n]+/)
    .map((item) => item.trim())
    .filter(Boolean)
    .map(parseCellText);
}

function parseMazeGridText(value: string) {
  try {
    const parsed = JSON.parse(value);
    return Array.isArray(parsed) ? parsed : [];
  } catch {
    return [];
  }
}

function updateBinaryInput(next: { arrayText?: string; targetText?: string }) {
  const arrayText = next.arrayText ?? arrayInputText.value;
  const targetText = next.targetText ?? binaryTargetText.value;
  const array = arrayText
    .split(",")
    .map((item) => item.trim())
    .filter(Boolean)
    .map(parseNumberLike);

  emit(
    "update:inputText",
    JSON.stringify(
      {
        array,
        target: parseNumberLike(targetText),
      },
      null,
      2
    )
  );
}

function updateArrayOnlyInput(arrayText: string) {
  const array = arrayText
    .split(",")
    .map((item) => item.trim())
    .filter(Boolean)
    .map(parseNumberLike);

  emit("update:inputText", JSON.stringify({ array }, null, 2));
}

function updateDijkstraInput(next: {
  rowsText?: string;
  colsText?: string;
  startText?: string;
  endText?: string;
  wallsText?: string;
}) {
  const rowsText = next.rowsText ?? gridInput.value.rowsText;
  const colsText = next.colsText ?? gridInput.value.colsText;
  const startText = next.startText ?? gridInput.value.startText;
  const endText = next.endText ?? gridInput.value.endText;
  const wallsText = next.wallsText ?? gridInput.value.wallsText;

  emit(
    "update:inputText",
    JSON.stringify(
      {
        rows: parseIntLike(rowsText),
        cols: parseIntLike(colsText),
        start: parseCellText(startText),
        end: parseCellText(endText),
        walls: parseWallsText(wallsText),
        weights: [],
      },
      null,
      2
    )
  );
}

function updateMazeInput(next: {
  rowsText?: string;
  colsText?: string;
  startText?: string;
  endText?: string;
  wallsText?: string;
  strategyText?: string;
  gridText?: string;
}) {
  const rowsText = next.rowsText ?? gridInput.value.rowsText;
  const colsText = next.colsText ?? gridInput.value.colsText;
  const startText = next.startText ?? gridInput.value.startText;
  const endText = next.endText ?? gridInput.value.endText;
  const strategyText = next.strategyText ?? gridInput.value.strategyText;
  const gridText = next.gridText ?? gridInput.value.gridText;

  emit(
    "update:inputText",
    JSON.stringify(
      {
        rows: parseIntLike(rowsText),
        cols: parseIntLike(colsText),
        start: parseCellText(startText),
        target: parseCellText(endText),
        grid: parseMazeGridText(gridText),
        strategy: strategyText === "bfs" ? "bfs" : "dfs",
      },
      null,
      2
    )
  );
}

async function applyTestCase(testId: string) {
  selectedTestId.value = testId;
  if (!testId) return;

  const testCase = testCases.value.find((test) => test.id === testId);
  if (!testCase || testCase.input === undefined) return;

  emit("update:inputText", JSON.stringify(testCase.input, null, 2));
  await nextTick();
  emit("submitInput");
}

function parseInputForAi() {
  try {
    return JSON.parse(props.inputText);
  } catch {
    return props.inputText;
  }
}

function buildStepContext() {
  if (!props.step) return null;
  return {
    step: props.step.step,
    type: props.step.type,
    description: props.step.description,
    variables: props.step.variables,
    resultStatus: props.step.resultStatus,
    result: props.step.result,
    pseudoLine: props.step.pseudoLine,
    codeLine: props.step.codeLine,
  };
}

function toggleAiBox() {
  showAiBox.value = !showAiBox.value;
  aiError.value = "";
}

function closeAiBox() {
  showAiBox.value = false;
}

async function submitAiQuestion() {
  if (!props.algorithm || isAiLoading.value) return;

  isAiLoading.value = true;
  aiError.value = "";
  aiAnswer.value = "";

  try {
    const response = await askAi({
      algorithmId: props.algorithm.id,
      algorithmName: props.algorithm.name,
      input: parseInputForAi(),
      currentStep: buildStepContext(),
      question: aiQuestion.value.trim() || "请解释当前算法步骤。",
    });
    aiAnswer.value = response.answer;
  } catch (error) {
    aiError.value = error instanceof Error ? error.message : "AI request failed.";
  } finally {
    isAiLoading.value = false;
  }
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

function renderMarkdown(source: string) {
  if (!source.trim()) return "";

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

</script>

<template>
  <article class="code-tabs-panel panel">
    <div class="panel-title compact-title">
      <span>Code</span>
      <div class="tab-switch">
        <button
          type="button"
          :class="{ active: activeTab === 'pseudo' }"
          @click="activeTab = 'pseudo'"
        >
          Pseudocode
        </button>
        <button
          type="button"
          :class="{ active: activeTab === 'source' }"
          @click="activeTab = 'source'"
        >
          Code
        </button>
      </div>
    </div>

    <div class="code-input-strip">
      <div class="code-input-head">
        <span>Input</span>
        <div class="input-actions">
          <button
            type="button"
            class="secondary-input ai-toggle"
            :class="{ active: showAiBox }"
            :disabled="!algorithm"
            title="提问 DeepSeek AI"
            @click="toggleAiBox"
          >
            <span class="ai-orb" aria-hidden="true"></span>
            <span class="ai-label">DeepSeek</span>
            <span class="ai-chip">AI</span>
          </button>
          <button
            v-if="isArraySort || isMaze"
            type="button"
            class="secondary-input"
            :disabled="!algorithm"
            @click="emit('randomInput')"
          >
            Random
          </button>
          <button type="button" class="apply-input" :disabled="!algorithm" @click="emit('submitInput')">
            Apply
          </button>
        </div>
      </div>

      <label v-if="testCases.length" class="testcase-picker">
        <span>测试用例</span>
        <select
          :value="selectedTestId"
          :disabled="!algorithm"
          @change="applyTestCase(($event.target as HTMLSelectElement).value)"
        >
          <option value="">选择一个测试场景</option>
          <option v-for="test in testCases" :key="test.id" :value="test.id">
            {{ test.title }} - {{ test.expected }}
          </option>
        </select>
      </label>

      <div v-if="isBinarySearch" class="binary-input-form">
        <p class="input-help">请输入一个升序数组，以及需要查找的目标值。数组元素用英文逗号分隔。</p>
        <label class="input-field wide">
          <span>Sorted Array</span>
          <input
            type="text"
            :value="arrayInputText"
            placeholder="1, 3, 5, 7, 9, 11"
            @input="updateBinaryInput({ arrayText: ($event.target as HTMLInputElement).value })"
            @keydown.enter.prevent="emit('submitInput')"
          />
        </label>
        <label class="input-field">
          <span>Target</span>
          <input
            type="text"
            :value="binaryTargetText"
            placeholder="7"
            @input="updateBinaryInput({ targetText: ($event.target as HTMLInputElement).value })"
            @keydown.enter.prevent="emit('submitInput')"
          />
        </label>
      </div>

      <div v-else-if="isArraySort" class="binary-input-form single-input-form">
        <p class="input-help">{{ arraySortHelp }}</p>
        <label class="input-field wide">
          <span>Unsorted Array</span>
          <input
            type="text"
            :value="arrayInputText"
            :placeholder="arraySortPlaceholder"
            @input="updateArrayOnlyInput(($event.target as HTMLInputElement).value)"
            @keydown.enter.prevent="emit('submitInput')"
          />
        </label>
      </div>

      <div v-else-if="isDijkstra" class="grid-input-form">
        <p class="input-help">请输入网格大小、起点、终点和墙体坐标。坐标格式为 row, col；墙体用分号分隔。</p>
        <label class="input-field">
          <span>Rows</span>
          <input
            type="text"
            :value="gridInput.rowsText"
            placeholder="9"
            @input="updateDijkstraInput({ rowsText: ($event.target as HTMLInputElement).value })"
            @keydown.enter.prevent="emit('submitInput')"
          />
        </label>
        <label class="input-field">
          <span>Cols</span>
          <input
            type="text"
            :value="gridInput.colsText"
            placeholder="16"
            @input="updateDijkstraInput({ colsText: ($event.target as HTMLInputElement).value })"
            @keydown.enter.prevent="emit('submitInput')"
          />
        </label>
        <label class="input-field">
          <span>Start</span>
          <input
            type="text"
            :value="gridInput.startText"
            placeholder="4, 2"
            @input="updateDijkstraInput({ startText: ($event.target as HTMLInputElement).value })"
            @keydown.enter.prevent="emit('submitInput')"
          />
        </label>
        <label class="input-field">
          <span>End</span>
          <input
            type="text"
            :value="gridInput.endText"
            placeholder="4, 13"
            @input="updateDijkstraInput({ endText: ($event.target as HTMLInputElement).value })"
            @keydown.enter.prevent="emit('submitInput')"
          />
        </label>
        <label class="input-field wall-field">
          <span>Walls</span>
          <textarea
            :value="gridInput.wallsText"
            rows="3"
            spellcheck="false"
            placeholder="1, 6; 2, 6; 3, 6"
            @input="updateDijkstraInput({ wallsText: ($event.target as HTMLTextAreaElement).value })"
            @keydown.ctrl.enter.prevent="emit('submitInput')"
          />
        </label>
      </div>

      <div v-else-if="isMaze" class="grid-input-form maze-input-form">
        <p class="input-help">迷宫使用二维数组：0 表示通道，1 表示墙体。修改 Grid 后点击 Apply，或点击 Random 使用内置可解迷宫。</p>
        <label class="input-field">
          <span>Rows</span>
          <input
            type="text"
            :value="gridInput.rowsText"
            placeholder="9"
            @input="updateMazeInput({ rowsText: ($event.target as HTMLInputElement).value })"
            @keydown.enter.prevent="emit('submitInput')"
          />
        </label>
        <label class="input-field">
          <span>Cols</span>
          <input
            type="text"
            :value="gridInput.colsText"
            placeholder="16"
            @input="updateMazeInput({ colsText: ($event.target as HTMLInputElement).value })"
            @keydown.enter.prevent="emit('submitInput')"
          />
        </label>
        <label class="input-field">
          <span>Start</span>
          <input
            type="text"
            :value="gridInput.startText"
            placeholder="4, 2"
            @input="updateMazeInput({ startText: ($event.target as HTMLInputElement).value })"
            @keydown.enter.prevent="emit('submitInput')"
          />
        </label>
        <label class="input-field">
          <span>Target</span>
          <input
            type="text"
            :value="gridInput.endText"
            placeholder="4, 13"
            @input="updateMazeInput({ endText: ($event.target as HTMLInputElement).value })"
            @keydown.enter.prevent="emit('submitInput')"
          />
        </label>
        <label class="input-field strategy-field">
          <span>Strategy</span>
          <select
            :value="gridInput.strategyText"
            @change="updateMazeInput({ strategyText: ($event.target as HTMLSelectElement).value })"
          >
            <option value="dfs">DFS 深度优先</option>
            <option value="bfs">BFS 广度优先</option>
          </select>
        </label>
        <label class="input-field maze-grid-field">
          <span>Maze Grid</span>
          <textarea
            :value="gridInput.gridText"
            rows="4"
            spellcheck="false"
            placeholder="[[1,1,1],[1,0,1],[1,1,1]]"
            @input="updateMazeInput({ gridText: ($event.target as HTMLTextAreaElement).value })"
            @keydown.ctrl.enter.prevent="emit('submitInput')"
          />
        </label>
      </div>

      <textarea
        v-else
        :value="inputText"
        spellcheck="false"
        rows="5"
        placeholder='{"array":[1,3,5,7,9,11],"target":7}'
        @input="emit('update:inputText', ($event.target as HTMLTextAreaElement).value)"
        @keydown.ctrl.enter.prevent="emit('submitInput')"
      />
    </div>

    <div v-if="showAiBox" class="ai-dialog-backdrop" @click.self="closeAiBox">
      <section class="ai-dialog" role="dialog" aria-modal="true" aria-labelledby="ai-dialog-title">
        <header class="ai-dialog-head">
          <div class="ai-dialog-brand">
            <span class="ai-orb" aria-hidden="true"></span>
            <div>
              <strong id="ai-dialog-title">DeepSeek AI</strong>
              <span>提问 about the current algorithm step</span>
            </div>
          </div>
          <button type="button" class="ai-close" title="关闭" @click="closeAiBox">X</button>
        </header>

        <div class="ai-dialog-compose">
          <textarea
            v-model="aiQuestion"
            rows="3"
            spellcheck="false"
            placeholder="提问 about the current step, variables, or code highlight..."
            @keydown.ctrl.enter.prevent="submitAiQuestion"
          />
          <button type="button" class="apply-input ai-send" :disabled="!algorithm || isAiLoading" @click="submitAiQuestion">
            {{ isAiLoading ? "思考中" : "提问" }}
          </button>
        </div>

        <div class="ai-dialog-body">
          <p v-if="aiError" class="ai-error">{{ aiError }}</p>
          <div v-else-if="aiAnswer" class="ai-answer markdown-body" v-html="aiAnswerHtml"></div>
          <p v-else class="ai-hint">
            DeepSeek 会结合当前算法、输入数据和执行步骤进行回答。
          </p>
        </div>
      </section>
    </div>

    <ol v-if="activeTab === 'pseudo'" class="code-list">
      <li
        v-for="(line, index) in algorithm?.pseudoCode ?? []"
        :key="`pseudo-${index}-${line}`"
        :class="{ active: step?.pseudoLine === index + 1 }"
      >
        {{ line }}
      </li>
    </ol>

    <ol v-else class="code-list source-code">
      <li
        v-for="(line, index) in algorithm?.code ?? []"
        :key="`source-${index}-${line}`"
        :class="{ active: step?.codeLine === index + 1 }"
      >
        {{ line }}
      </li>
    </ol>
  </article>
</template>
