import type { AlgorithmInfo, RunResult } from './types.ts'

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
  return response.json() as Promise<T>
}

export const listAlgorithms = () => request<AlgorithmInfo[]>('/api/algorithms')

export const runAlgorithm = (id: string, input: unknown) =>
  request<RunResult>(`/api/algorithms/${id}/run`, { method: 'POST', body: { input } })
