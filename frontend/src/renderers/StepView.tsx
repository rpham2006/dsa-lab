import type { Step } from '../types.ts'
import { ArrayView } from './ArrayView.tsx'
import { GraphView } from './GraphView.tsx'
import { HashView } from './HashView.tsx'
import { LinearView } from './LinearView.tsx'
import { HeapView, TreeView } from './TreeView.tsx'

/** Which marks each kind of drawing can show, for the colour key. */
export const LEGENDS: Record<string, string[]> = {
  array: ['compare', 'swap', 'sorted', 'found', 'pivot', 'min', 'write', 'range'],
  list: ['visit', 'found', 'new'],
  stack: ['new', 'top'],
  queue: ['new', 'front'],
  hash: ['hash', 'found', 'new', 'removed'],
  tree: ['visit', 'found', 'new'],
  heap: ['compare', 'swap', 'new', 'min'],
  graph: ['current', 'frontier', 'visited', 'cycle'],
}

function Drawing({ step }: { step: Step }) {
  switch (step.kind) {
    case 'list':
    case 'stack':
    case 'queue':
      return <LinearView step={step} layout={step.kind} />
    case 'hash':
      return <HashView step={step} />
    case 'tree':
      return <TreeView step={step} label="tree" />
    case 'heap':
      return <HeapView step={step} />
    case 'graph':
      return <GraphView step={step} />
    default:
      return <ArrayView step={step} />
  }
}

/** Picks the drawing for a step's kind. */
export function StepView({ step }: { step: Step }) {
  const legend = LEGENDS[step.kind] ?? LEGENDS.array
  return (
    <div className="stage">
      <Drawing step={step} />
      <p className="legend" aria-label="Colour key">
        {legend.map((name) => (
          <span key={name} className="chip" data-mark={name}>{name}</span>
        ))}
      </p>
    </div>
  )
}
