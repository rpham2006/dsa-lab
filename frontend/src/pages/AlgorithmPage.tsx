import { useCallback, useEffect, useRef, useState } from 'react'
import { Link, useParams } from 'react-router-dom'
import { markViewed, runAlgorithm } from '../api.ts'
import { useAlgorithms } from '../AlgorithmsContext.tsx'
import { useAuth } from '../AuthContext.tsx'
import { ArrayInput } from '../components/ArrayInput.tsx'
import { GraphInput } from '../components/GraphInput.tsx'
import { OpsInput } from '../components/OpsInput.tsx'
import { Player } from '../components/Player.tsx'
import type { AlgorithmInfo, Step } from '../types.ts'

export function AlgorithmPage() {
  const { id } = useParams()
  const { algorithms, loading } = useAlgorithms()
  const algorithm = algorithms.find((a) => a.id === id)
  if (loading) return <p>Loading…</p>
  if (!algorithm) return <p role="alert" className="error">We do not have that algorithm.</p>
  return <Runner key={algorithm.id} algorithm={algorithm} />
}

function InputEditor(props: { algorithm: AlgorithmInfo; busy: boolean; onRun: (input: Record<string, unknown>) => void }) {
  switch (props.algorithm.input_kind) {
    case 'ops':
      return <OpsInput {...props} />
    case 'graph':
      return <GraphInput {...props} />
    default:
      return <ArrayInput {...props} />
  }
}

function Runner({ algorithm }: { algorithm: AlgorithmInfo }) {
  const [steps, setSteps] = useState<Step[] | null>(null)
  const [runId, setRunId] = useState(0)
  const [error, setError] = useState<string | null>(null)
  const [busy, setBusy] = useState(false)
  const started = useRef(false)
  const { user } = useAuth()
  const reported = useRef(false)

  const run = useCallback(
    async (input: Record<string, unknown>) => {
      setBusy(true)
      try {
        const result = await runAlgorithm(algorithm.id, input)
        setSteps(result.steps)
        setRunId((n) => n + 1)
        setError(null)
      } catch (e) {
        setError((e as Error).message)
      } finally {
        setBusy(false)
      }
    },
    [algorithm.id],
  )

  useEffect(() => {
    if (started.current) return
    started.current = true
    void run(algorithm.default_input)
  }, [algorithm, run])

  // Reaching the last step counts as watching it. Saved once per visit, and only for logged-in learners.
  const finished = useCallback(() => {
    if (!user || reported.current) return
    reported.current = true
    markViewed(algorithm.id).catch(() => {
      reported.current = false
    })
  }, [user, algorithm.id])

  return (
    <div>
      <h1>{algorithm.name}</h1>
      <p className="lead">{algorithm.description}</p>
      <p className="facts">
        Time: {algorithm.time} · Extra space: {algorithm.space} · <Link to={`/quiz/${algorithm.id}`}>Quiz me on this</Link>
      </p>
      <InputEditor algorithm={algorithm} busy={busy} onRun={run} />
      {error && <p role="alert" className="error">{error}</p>}
      {steps && <Player key={runId} steps={steps} onFinished={finished} />}
    </div>
  )
}
