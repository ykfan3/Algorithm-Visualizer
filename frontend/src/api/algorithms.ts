/**
 * 前端 API 请求封装。
 *
 * 本文件集中管理浏览器到 FastAPI 后端的请求，包括算法 steps 生成、随机输入、
 * 登录认证、历史记录、DeepSeek AI 和学习反馈。统一封装请求有助于维护 token、错误提示
 * 和前后端数据结构的一致性。
 */import type { AlgorithmDetail, AlgorithmSummary, StepsResponse, TestResult } from "../types/algorithm";

const API_BASE = "/api";
const AUTH_TOKEN_KEY = "algorithm_vision_auth_token";

export function getAuthToken(): string {
  return localStorage.getItem(AUTH_TOKEN_KEY) ?? "";
}

export function setAuthToken(token: string): void {
  localStorage.setItem(AUTH_TOKEN_KEY, token);
}

export function clearAuthToken(): void {
  localStorage.removeItem(AUTH_TOKEN_KEY);
}

async function request<T>(path: string, options?: RequestInit): Promise<T> {
  const response = await fetch(`${API_BASE}${path}`, {
    headers: {
      "Content-Type": "application/json",
      ...(getAuthToken() ? { Authorization: `Bearer ${getAuthToken()}` } : {}),
      ...(options?.headers ?? {})
    },
    ...options
  });

  if (!response.ok) {
    const message = await response.text();
    let detail = message;
    try {
      const parsed = JSON.parse(message) as { detail?: string };
      detail = parsed.detail ?? message;
    } catch {
      detail = message;
    }
    throw new Error(detail || `Request failed: ${response.status}`);
  }

  return response.json() as Promise<T>;
}

export function fetchAlgorithms(): Promise<AlgorithmSummary[]> {
  return request<AlgorithmSummary[]>("/algorithms");
}

export function fetchAlgorithm(id: string): Promise<AlgorithmDetail> {
  return request<AlgorithmDetail>(`/algorithms/${id}`);
}

export function generateSteps(id: string, input: unknown): Promise<StepsResponse> {
  return request<StepsResponse>(`/algorithms/${id}/steps`, {
    method: "POST",
    body: JSON.stringify({ input })
  });
}

export function randomInput(id: string): Promise<{ input: unknown }> {
  return request<{ input: unknown }>(`/algorithms/${id}/random-input`, {
    method: "POST"
  });
}

export function runTest(id: string, testId: string): Promise<TestResult> {
  return request<TestResult>(`/algorithms/${id}/tests/${testId}/run`, {
    method: "POST"
  });
}
export interface AiAskPayload {
  algorithmId?: string;
  algorithmName?: string;
  input?: unknown;
  currentStep?: unknown;
  question?: string;
}

export interface AiAskResponse {
  answer: string;
  model: string;
  configured: boolean;
}

export function askAi(payload: AiAskPayload): Promise<AiAskResponse> {
  return request<AiAskResponse>("/ai/ask", {
    method: "POST",
    body: JSON.stringify(payload)
  });
}
export interface UserProfile {
  id: number;
  username: string;
  createdAt: string;
}

export interface AuthResponse {
  user: UserProfile;
  token: string;
}

export function register(username: string, password: string): Promise<AuthResponse> {
  return request<AuthResponse>("/auth/register", {
    method: "POST",
    body: JSON.stringify({ username, password })
  });
}

export function login(username: string, password: string): Promise<AuthResponse> {
  return request<AuthResponse>("/auth/login", {
    method: "POST",
    body: JSON.stringify({ username, password })
  });
}

export function fetchMe(): Promise<{ user: UserProfile }> {
  return request<{ user: UserProfile }>("/auth/me");
}

export function logout(): Promise<{ status: string }> {
  return request<{ status: string }>("/auth/logout", {
    method: "POST"
  });
}


export interface ExecutionRecord {
  id: number;
  algorithmId: string;
  inputJson: string;
  finalResult: string;
  stepCount: number;
  createdAt: string;
}

export interface AiChatRecord {
  id: number;
  algorithmId?: string;
  question: string;
  answer: string;
  currentStepJson?: string;
  createdAt: string;
}

export function fetchExecutionRecords(): Promise<{ items: ExecutionRecord[] }> {
  return request<{ items: ExecutionRecord[] }>("/records/executions");
}

export function fetchAiChatRecords(): Promise<{ items: AiChatRecord[] }> {
  return request<{ items: AiChatRecord[] }>("/records/ai-chats");
}

export interface LearningAnswerPayload {
  executionRecordId?: number | null;
  algorithmId: string;
  stepIndex: number;
  questionId: string;
  question: string;
  userAnswer: string;
  correctAnswer: string;
  isCorrect: boolean;
  explanation: string;
  knowledgePoint: string;
}

export interface LearningRecord extends LearningAnswerPayload {
  id: number;
  createdAt: string;
}

export interface LearningReport {
  executionRecordId: number;
  algorithmId: string;
  createdAt: string;
  stepCount: number;
  totalQuestions: number;
  correctCount: number;
  wrongCount: number;
  accuracy: number;
  strongPoints: string[];
  weakPoints: string[];
  summary: string;
  suggestions: string[];
  records: LearningRecord[];
}

export function saveLearningAnswer(payload: LearningAnswerPayload): Promise<{ success: boolean; recordId: number }> {
  return request<{ success: boolean; recordId: number }>("/learning/answer", {
    method: "POST",
    body: JSON.stringify(payload)
  });
}

export function fetchLearningRecords(algorithmId?: string): Promise<{ items: LearningRecord[] }> {
  const query = algorithmId ? `?algorithm_id=${encodeURIComponent(algorithmId)}` : "";
  return request<{ items: LearningRecord[] }>(`/learning/records${query}`);
}

export function generateLearningReport(executionRecordId: number): Promise<LearningReport> {
  return request<LearningReport>("/learning/report", {
    method: "POST",
    body: JSON.stringify({ executionRecordId })
  });
}
