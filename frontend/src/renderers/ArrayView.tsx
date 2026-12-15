import type { Step } from '../types.ts'
import { markFor } from './marks.ts'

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
