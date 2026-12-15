import type { GraphData, Step } from '../types.ts'
import { markFor } from './marks.ts'

const SIZE = 320
const CENTER = SIZE / 2
const RING = 120
const NODE_R = 20

export function nodePositions(names: string[]): Record<string, { x: number; y: number }> {
  const positions: Record<string, { x: number; y: number }> = {}
  names.forEach((name, i) => {
    // Spread nodes around a circle, starting at the top. One node sits in the middle.
    const angle = (2 * Math.PI * i) / names.length - Math.PI / 2
    positions[name] = names.length === 1
      ? { x: CENTER, y: CENTER }
      : { x: CENTER + RING * Math.cos(angle), y: CENTER + RING * Math.sin(angle) }
  })
  return positions
}

const AUX_TITLES: Record<string, string> = {
  queue: 'Queue (front first)',
  path: 'Current path',
  order: 'Order so far',
  distances: 'Shortest distance found so far',
  incoming: 'Arrows still pointing in',
}

export function auxText(value: string[] | Record<string, number | null>): string {
  if (Array.isArray(value)) return value.length === 0 ? '(empty)' : value.join(', ')
  return Object.entries(value).map(([name, n]) => `${name}: ${n === null ? '∞' : n}`).join('   ')
}

export function GraphView({ step }: { step: Step }) {
  const graph = step.data as GraphData
  const at = nodePositions(graph.nodes)
  return (
    <div>
      <svg className="graph" viewBox={`0 0 ${SIZE} ${SIZE}`} role="img"
        aria-label={`Graph with ${graph.nodes.length} nodes and ${graph.edges.length} edges`}>
        <defs>
          <marker id="arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
            <path d="M 0 0 L 10 5 L 0 10 z" className="arrow-head" />
          </marker>
        </defs>
        {graph.edges.map((edge) => {
          const id = `${edge.from}-${edge.to}`
          const a = at[edge.from]
          const b = at[edge.to]
          const length = Math.hypot(b.x - a.x, b.y - a.y)
          const dx = (b.x - a.x) / length
          const dy = (b.y - a.y) / length
          const active = step.marks['edge-active']?.includes(id)
          return (
            <g key={id} className={active ? 'edge active' : 'edge'}>
              <line x1={a.x + dx * NODE_R} y1={a.y + dy * NODE_R} x2={b.x - dx * (NODE_R + 2)} y2={b.y - dy * (NODE_R + 2)}
                markerEnd={graph.directed ? 'url(#arrow)' : undefined} />
              {graph.weighted && (
                <text x={(a.x + b.x) / 2 - dy * 10} y={(a.y + b.y) / 2 + dx * 10} textAnchor="middle" className="weight">
                  {edge.weight}
                </text>
              )}
            </g>
          )
        })}
        {graph.nodes.map((name) => (
          <g key={name} className="graph-node" data-mark={markFor(name, step.marks)}>
            <circle cx={at[name].x} cy={at[name].y} r={NODE_R} />
            <text x={at[name].x} y={at[name].y} textAnchor="middle" dominantBaseline="central">{name}</text>
          </g>
        ))}
      </svg>
      <dl className="aux">
        {Object.entries(graph.aux).map(([key, value]) => (
          <div key={key}>
            <dt>{AUX_TITLES[key] ?? key}</dt>
            <dd>{auxText(value)}</dd>
          </div>
        ))}
      </dl>
    </div>
  )
}
