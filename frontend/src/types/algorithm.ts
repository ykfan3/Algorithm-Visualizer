export type AlgorithmStatus = "ready" | "planned";

export interface AlgorithmSummary {
  id: string;
  name: string;
  category: string;
  difficulty: string;
  status: AlgorithmStatus;
}

export interface AlgorithmDetail extends AlgorithmSummary {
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

export interface ExecutionStep {
  step: number;
  type: string;
  data: Record<string, unknown>;
  active: Array<number | string>;
  pseudoLine: number;
  codeLine: number;
  variables: Record<string, unknown>;
  description: string;
  isFinished: boolean;
  resultStatus: string;
  result: string;
}

export interface StepsResponse {
  algorithmId: string;
  input: unknown;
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
