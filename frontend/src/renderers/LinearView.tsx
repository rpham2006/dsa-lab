import type { Step } from '../types.ts'
import { markFor } from './marks.ts'

export type Layout = 'list' | 'stack' | 'queue'

const ENDS: Record<Layout, [string, string]> = { list: ['head', 'tail'], stack: ['top', 'bottom'], queue: ['front', 'back'] }

/** Linked list, stack and queue: a line of boxes. The stack stands upright with its top first. */
export function LinearView({ step, layout }: { step: Step; layout: Layout }) {
  const items = step.data as number[]
  const [first, last] = ENDS[layout]
  const order = layout === 'stack' ? items.map((_, i) => items.length - 1 - i) : items.map((_, i) => i)
  return (
    <div className={`linear ${layout}`} role="img" aria-label={`${layout} with ${items.length} items: ${items.join(', ')}`}>
      {items.length === 0 && <p className="empty">(empty)</p>}
      {order.map((index, position) => (
        <div className="slot" key={index} data-mark={markFor(index, step.marks)}>
          <div className="box">{items[index]}</div>
          {layout === 'list' && position < items.length - 1 && <span className="arrow" aria-hidden="true">→</span>}
          <span className="end">
            {position === 0 ? first : position === items.length - 1 ? last : ''}
          </span>
        </div>
      ))}
    </div>
  )
}
