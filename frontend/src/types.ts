export type Id = number | string

export interface Step {
  kind: string
  data: unknown
  focus: Id[]
  marks: Record<string, Id[]>
  note: string
}

export interface AlgorithmInfo {
  id: string
  name: string
  topic: string
  kind: string
  input_kind: string
  description: string
  time: string
  space: string
  default_input: Record<string, unknown>
  ops: Record<string, boolean> | null
  graph: { weighted: boolean; directed: 'choose' | 'always'; needs_start: boolean } | null
}

export interface RunResult {
  algorithm: string
  kind: string
  steps: Step[]
}

export interface TreeData {
  root: number | null
  nodes: { id: number; value: number; left: number | null; right: number | null }[]
}

export interface GraphData {
  nodes: string[]
  edges: { from: string; to: string; weight: number }[]
  directed: boolean
  weighted: boolean
  aux: Record<string, string[] | Record<string, number | null>>
}

export interface Question {
  token: string
  algorithm: string
  kind: string
  type: string
  prompt: string
  choices: string[]
  steps: Step[]
}

export interface AnswerResult {
  correct: boolean
  answer: number
  explanation: string
  next_step: Step
  recorded: boolean
}

export interface ProgressRow {
  id: string
  name: string
  topic: string
  viewed: boolean
  attempts: number
  correct: number
  accuracy: number | null
  mastered: boolean
}

export interface Progress {
  algorithms: ProgressRow[]
  totals: { algorithms: number; viewed: number; mastered: number; attempts: number; correct: number; accuracy: number | null }
  weak_spots: string[]
  recent: { algorithm: string; name: string; correct: boolean; when: string }[]
}
