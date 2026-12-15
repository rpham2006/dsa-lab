import type { Step } from '../types.ts'
import { markFor } from './marks.ts'

/** Rows of buckets, each with its chain of values. */
export function HashView({ step }: { step: Step }) {
  const table = step.data as number[][]
  return (
    <div className="hash" role="img" aria-label={`Hash table with ${table.length} buckets`}>
      {table.map((chain, bucket) => (
        <div className="bucket" key={bucket} data-mark={markFor(bucket, step.marks)}>
          <span className="bucket-id">{bucket}</span>
          {chain.length === 0 && <span className="empty">empty</span>}
          {chain.map((value, i) => (
            <span className="chain" key={i}>
              {i > 0 && <span className="arrow" aria-hidden="true">→</span>}
              <span className="box">{value}</span>
            </span>
          ))}
        </div>
      ))}
    </div>
  )
}
