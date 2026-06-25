export type AlgorithmStatus = "ready" | "planned";

export interface AlgorithmSummary {
  id: string;
  name: string;
  category: string;
  difficulty: string;
  status: AlgorithmStatus;
}

export interface AlgorithmDetail extends AlgorithmSummary {
  // 当前步骤的教学说明，解释算法为什么执行到这一步。
  description: string;
  inputFormat: string;
  timeComplexity: string;
  spaceComplexity: string;
  defaultInput: unknown;
  pseudoCode: string[];
  code: string[];
  tests: TestCase[];
}

export interface TestCase {
  id: string;
  title: string;
  input?: unknown;
  expected: string;
}

export interface StepQuestion {
  id: string;
  type: "single-choice";
  title: string;
  options: string[];
  answer: string;
  explanation: string;
  knowledgePoint: string;
}

/**
 * ExecutionStep 表示算法执行过程中的一个状态节点。
 *
 * 系统采用 steps 驱动机制：后端根据算法逻辑生成完整 steps，前端保存 steps 数组。
 * 用户播放、单步或回退时，只改变当前 stepIndex，页面再根据当前 step 渲染可视化状态、
 * 变量信息、伪代码高亮、源代码高亮和步骤说明。
 *
 * 这种设计避免前端重复计算算法逻辑，也使二分查找、排序算法、Dijkstra 和迷宫求解
 * 能够接入同一套工作台。steps 结构由组长于凯帆结合各成员算法拆解内容统一整理，
 * 开发过程中曾借助 Codex 形成初稿，后续经过小组人工审查、字段调整和联调验证。
 */export interface ExecutionStep {
  // 当前步骤编号，用于播放、回退、历史步骤定位和页面显示。
  step: number;
  // 步骤类型，例如 compare、swap、visit、backtrack、done，前端可据此区分展示状态。
  type: string;
  // 当前算法数据状态，例如数组、图节点、距离表、迷宫网格、指针或路径集合。
  data: Record<string, unknown>;
  active: Array<number | string>;
  // 当前步骤对应的伪代码行号，用于右侧 Pseudocode 高亮。
  pseudoLine: number;
  // 当前步骤对应的源代码行号，用于右侧 Code 高亮。
  codeLine: number;
  // 当前关键变量，例如 left、mid、right、pivot、distance、queue、pathLength 等。
  variables: Record<string, unknown>;
  // 当前步骤的教学说明，解释算法为什么执行到这一步。
  description: string;
  isFinished: boolean;
  resultStatus: string;
  result: string;
  // 可选交互题。学习模式开启时，当前步骤带 question 会触发学习反馈弹窗。
  question?: StepQuestion;
}

export interface StepsResponse {
  algorithmId: string;
  input: unknown;
  executionRecordId?: number | null;
  steps: ExecutionStep[];
}

export interface TestResult {
  testId: string;
  title: string;
  expected: string;
  actual: string;
  passed: boolean;
  finalStep?: ExecutionStep;
}
