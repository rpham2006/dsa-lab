import { useState } from 'react'
import type { AlgorithmInfo } from '../types.ts'

export const parseNodes = (text: string): string[] => text.split(/[\s,]+/).filter(Boolean)

/** One edge per line: "A B" or "A B 4" (a dash or arrow between the names works too). */
export function parseEdges(text: string): { edges: (string | number)[][] } | { error: string } {
  const edges: (string | number)[][] = []
  for (const line of text.split('\n')) {
    const parts = line.replace(/[-,>]+/g, ' ').split(/\s+/).filter(Boolean)
    if (parts.length === 0) continue
    if (parts.length !== 2 && parts.length !== 3) return { error: `Line "${line.trim()}" should look like: A B  or  A B 4` }
    if (parts.length === 3 && !/^\d+$/.test(parts[2])) return { error: `The weight in "${line.trim()}" must be a whole number.` }
    edges.push(parts.length === 3 ? [parts[0], parts[1], Number(parts[2])] : [parts[0], parts[1]])
  }
  return { edges }
}

const edgeLine = (edge: (string | number)[]) => edge.join(' ')

interface Props {
  algorithm: AlgorithmInfo
  busy: boolean
  onRun: (input: Record<string, unknown>) => void
}

export function GraphInput({ algorithm, busy, onRun }: Props) {
  const options = algorithm.graph!
  const defaults = algorithm.default_input as { nodes: string[]; edges: (string | number)[][]; start?: string; directed?: boolean }
  const [nodesText, setNodesText] = useState(defaults.nodes.join(' '))
  const [edgesText, setEdgesText] = useState(defaults.edges.map(edgeLine).join('\n'))
  const [start, setStart] = useState(defaults.start ?? '')
  const [directed, setDirected] = useState(defaults.directed ?? false)
  const [problem, setProblem] = useState<string | null>(null)
  const nodes = parseNodes(nodesText)

  function submit(event: { preventDefault(): void }) {
    event.preventDefault()
    const parsed = parseEdges(edgesText)
    if ('error' in parsed) return setProblem(parsed.error)
    if (options.needs_start && !nodes.includes(start)) return setProblem('Pick a start node from your list of nodes.')
    setProblem(null)
    onRun({
      nodes,
      edges: parsed.edges,
      ...(options.needs_start ? { start } : {}),
      ...(options.directed === 'choose' ? { directed } : {}),
    })
  }

  return (
    <form className="input-form graph-form" onSubmit={submit}>
      <label>
        Nodes (names separated by spaces)
        <input value={nodesText} onChange={(e) => setNodesText(e.target.value)} />
      </label>
      <label>
        Edges, one per line{options.weighted ? ' (with a weight, like A B 4)' : ''}
        <textarea rows={6} value={edgesText} onChange={(e) => setEdgesText(e.target.value)} />
      </label>
      {options.needs_start && (
        <label>
          Start node
          <select value={start} onChange={(e) => setStart(e.target.value)}>
            {!nodes.includes(start) && <option value={start}>{start || 'choose…'}</option>}
            {nodes.map((n) => (
              <option key={n} value={n}>{n}</option>
            ))}
          </select>
        </label>
      )}
      {options.directed === 'choose' && (
        <label className="check">
          <input type="checkbox" checked={directed} onChange={(e) => setDirected(e.target.checked)} />
          Edges are one-way arrows
        </label>
      )}
      <button type="submit" disabled={busy}>Run</button>
      {problem && <p role="alert" className="error">{problem}</p>}
    </form>
  )
}
