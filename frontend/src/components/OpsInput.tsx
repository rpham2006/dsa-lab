import { useState } from 'react'
import type { AlgorithmInfo } from '../types.ts'

interface Op {
  op: string
  value?: number
}

const label = (o: Op) => `${o.op.replace('_', ' ')}${o.value === undefined ? '' : ` ${o.value}`}`

interface Props {
  algorithm: AlgorithmInfo
  busy: boolean
  onRun: (input: Record<string, unknown>) => void
}

/** Build a list of operations (push 3, pop, ...) and run them one after another. */
export function OpsInput({ algorithm, busy, onRun }: Props) {
  const allowed = algorithm.ops!
  const names = Object.keys(allowed)
  const [ops, setOps] = useState<Op[]>((algorithm.default_input as { ops: Op[] }).ops)
  const [name, setName] = useState(names[0])
  const [value, setValue] = useState('')
  const [problem, setProblem] = useState<string | null>(null)
  const needsValue = allowed[name]

  function add(event: { preventDefault(): void }) {
    event.preventDefault()
    const number = Number(value)
    if (needsValue && (value.trim() === '' || !Number.isInteger(number))) {
      return setProblem('Type a whole number for this operation.')
    }
    setProblem(null)
    setOps([...ops, needsValue ? { op: name, value: number } : { op: name }])
    setValue('')
  }

  function run() {
    if (ops.length === 0) return setProblem('Add at least one operation first.')
    setProblem(null)
    onRun({ ops })
  }

  return (
    <div className="ops">
      <form className="input-form" onSubmit={add}>
        <label>
          Operation
          <select value={name} onChange={(e) => setName(e.target.value)}>
            {names.map((n) => (
              <option key={n} value={n}>{n.replace('_', ' ')}</option>
            ))}
          </select>
        </label>
        {needsValue && (
          <label>
            Value
            <input value={value} onChange={(e) => setValue(e.target.value)} size={6} />
          </label>
        )}
        <button type="submit">Add</button>
      </form>
      <ol className="op-list" aria-label="Operations to run">
        {ops.map((o, i) => (
          <li key={i}>
            {label(o)}
            <button type="button" aria-label={`Remove ${label(o)}`} onClick={() => setOps(ops.filter((_, j) => j !== i))}>×</button>
          </li>
        ))}
      </ol>
      <div className="input-form">
        <button type="button" onClick={() => setOps([])}>Clear</button>
        <button type="button" className="primary" disabled={busy} onClick={run}>Run</button>
      </div>
      {problem && <p role="alert" className="error">{problem}</p>}
    </div>
  )
}
