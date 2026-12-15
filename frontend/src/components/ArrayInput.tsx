import { useState } from 'react'
import type { AlgorithmInfo } from '../types.ts'

export function parseNumbers(text: string): number[] | null {
  const parts = text.split(/[\s,]+/).filter(Boolean)
  const numbers = parts.map(Number)
  return numbers.length > 0 && numbers.every(Number.isInteger) ? numbers : null
}

export const randomValues = (count = 8) => Array.from({ length: count }, () => 1 + Math.floor(Math.random() * 99))

interface Props {
  algorithm: AlgorithmInfo
  busy: boolean
  onRun: (input: Record<string, unknown>) => void
}

/** Lets the learner type their own numbers (and a target, for searches). */
export function ArrayInput({ algorithm, busy, onRun }: Props) {
  const defaults = algorithm.default_input as { values: number[]; target?: number }
  const [text, setText] = useState(defaults.values.join(', '))
  const [target, setTarget] = useState(String(defaults.target ?? ''))
  const [problem, setProblem] = useState<string | null>(null)
  const isSearch = algorithm.input_kind === 'search'

  function submit(event: { preventDefault(): void }) {
    event.preventDefault()
    const values = parseNumbers(text)
    if (!values) return setProblem('Type whole numbers separated by commas, like 5, 2, 9.')
    const targetNumber = Number(target)
    if (isSearch && (target.trim() === '' || !Number.isInteger(targetNumber))) {
      return setProblem('The target must be a whole number.')
    }
    setProblem(null)
    onRun(isSearch ? { values, target: targetNumber } : { values })
  }

  function shuffle() {
    const values = randomValues()
    setText(values.join(', '))
    if (isSearch) setTarget(String(values[Math.floor(Math.random() * values.length)]))
  }

  return (
    <form className="input-form" onSubmit={submit}>
      <label>
        Numbers
        <input value={text} onChange={(e) => setText(e.target.value)} />
      </label>
      {isSearch && (
        <label>
          Target
          <input value={target} onChange={(e) => setTarget(e.target.value)} size={5} />
        </label>
      )}
      <button type="button" onClick={shuffle}>Random</button>
      <button type="submit" disabled={busy}>Run</button>
      {problem && <p role="alert" className="error">{problem}</p>}
    </form>
  )
}
