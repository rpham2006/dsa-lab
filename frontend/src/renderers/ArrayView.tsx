import type { Step } from '../types.ts'

/** Mark names, in the order that decides which colour wins when an item has several. */
export const MARK_ORDER = ['found', 'swap', 'compare', 'pivot', 'min', 'write', 'sorted', 'range'] as const

export function markFor(index: number, marks: Step['marks']): string {
  return MARK_ORDER.find((name) => marks[name]?.includes(index)) ?? 'none'
}

export function ArrayView({ step }: { step: Step }) {
  const values = step.data as number[]
  const low = Math.min(...values)
  const spread = Math.max(...values) - low
  const description = `Array of ${values.length} items: ${values.join(', ')}`
  return (
    <div className="array" role="img" aria-label={description}>
      {values.map((value, index) => {
        const mark = markFor(index, step.marks)
        const height = 20 + (spread === 0 ? 40 : (80 * (value - low)) / spread)
        return (
          <div className="cell" key={index} data-mark={mark}>
            <div className="bar" style={{ height: `${height}%` }}>
              <span className="value">{value}</span>
            </div>
            <span className="index">{index}</span>
            {mark !== 'none' && <span className="mark-label">{mark}</span>}
          </div>
        )
      })}
    </div>
  )
}

export const ARRAY_LEGEND = ['compare', 'swap', 'sorted', 'found', 'pivot', 'min', 'write', 'range']
