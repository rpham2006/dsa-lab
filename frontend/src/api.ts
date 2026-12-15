import type { AlgorithmInfo, AnswerResult, Progress, Question, RunResult } from './types.ts'

export class ApiError extends Error {
  status: number
  constructor(status: number, message: string) {
    super(message)
    this.status = status
  }
}

/** Calls the backend and turns error replies into an ApiError with a readable message. */
export async function request<T>(path: string, init: { method?: string; body?: unknown } = {}): Promise<T> {
  const response = await fetch(path, {
    method: init.method ?? 'GET',
    headers: init.body === undefined ? undefined : { 'Content-Type': 'application/json' },
    body: init.body === undefined ? undefined : JSON.stringify(init.body),
  })
  if (!response.ok) {
    const body = await response.json().catch(() => ({}))
    throw new ApiError(response.status, typeof body.detail === 'string' ? body.detail : 'Something went wrong. Please try again.')
  }
  if (response.status === 204) return undefined as T
  return response.json() as Promise<T>
}

export const listAlgorithms = () => request<AlgorithmInfo[]>('/api/algorithms')

export const runAlgorithm = (id: string, input: unknown) =>
  request<RunResult>(`/api/algorithms/${id}/run`, { method: 'POST', body: { input } })

export interface User {
  email: string
}

export const fetchMe = () => request<{ user: User | null }>('/api/auth/me')

export const sendCredentials = (mode: 'login' | 'register', email: string, password: string) =>
  request<{ user: User }>(`/api/auth/${mode}`, { method: 'POST', body: { email, password } })

export const sendLogout = () => request<void>('/api/auth/logout', { method: 'POST' })

export const startQuiz = (algorithm: string) => request<Question>('/api/quiz/start', { method: 'POST', body: { algorithm } })

export const answerQuiz = (token: string, choice: number) =>
  request<AnswerResult>('/api/quiz/answer', { method: 'POST', body: { token, choice } })

export const fetchProgress = () => request<Progress>('/api/progress')

export const markViewed = (algorithm: string) => request<void>(`/api/progress/viewed/${algorithm}`, { method: 'POST' })
