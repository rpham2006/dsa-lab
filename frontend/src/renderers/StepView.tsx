import type { Step } from '../types.ts'
import { ARRAY_LEGEND, ArrayView } from './ArrayView.tsx'

/** Picks the drawing for a step's kind. */
export function StepView({ step }: { step: Step }) {
  return (
    <div className="stage">
      <ArrayView step={step} />
      <p className="legend" aria-label="Colour key">
        {ARRAY_LEGEND.map((name) => (
          <span key={name} className="chip" data-mark={name}>{name}</span>
        ))}
      </p>
    </div>
  )
}
