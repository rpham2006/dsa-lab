import { useEffect } from 'react'
import { usePlayer } from '../usePlayer.ts'
import type { Step } from '../types.ts'
import { StepView } from '../renderers/StepView.tsx'

export const SPEEDS = [0.5, 1, 2, 4]

interface Props {
  steps: Step[]
  /** Called once when the learner reaches the final step. */
  onFinished?: () => void
  /** Which step to show first. Quizzes start on the step the question is about. */
  startAt?: number
}

export function Player({ steps, onFinished, startAt }: Props) {
  const player = usePlayer(steps.length, startAt)
  const step = steps[player.index]

  // The final step is when we count the algorithm as watched.
  const { atEnd } = player
  useEffect(() => {
    if (atEnd) onFinished?.()
  }, [atEnd, onFinished])

  return (
    <section className="player" aria-label="Step player">
      <StepView step={step} />
      <p className="note" aria-live="polite">
        {step.note}
      </p>
      <div className="controls">
        <button onClick={player.reset} disabled={player.atStart} aria-label="Restart">⏮</button>
        <button onClick={player.back} disabled={player.atStart} aria-label="Step back">◀</button>
        <button onClick={player.toggle} aria-label={player.playing ? 'Pause' : 'Play'}>
          {player.playing ? '⏸' : '▶'}
        </button>
        <button onClick={player.forward} disabled={player.atEnd} aria-label="Step forward">▶|</button>
        <label>
          Speed
          <select value={player.speed} onChange={(e) => player.setSpeed(Number(e.target.value))}>
            {SPEEDS.map((s) => (
              <option key={s} value={s}>{s}x</option>
            ))}
          </select>
        </label>
      </div>
      <label className="scrubber">
        Step {player.index + 1} of {steps.length}
        <input
          type="range"
          min={0}
          max={player.last}
          value={player.index}
          onChange={(e) => player.seek(Number(e.target.value))}
        />
      </label>
    </section>
  )
}
