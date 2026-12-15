import type { Step, TreeData } from '../types.ts'
import { markFor } from './marks.ts'

const X_GAP = 56
const Y_GAP = 70
const MARGIN = 30

export interface Placed {
  id: number
  value: number
  x: number
  y: number
  parent: number | null
}

/** Puts each node at its in-order position across, and its depth down. */
export function layoutTree(tree: TreeData): { nodes: Placed[]; width: number; height: number } {
  const byId = new Map(tree.nodes.map((n) => [n.id, n]))
  const placed: Placed[] = []
  let column = 0
  function visit(id: number | null, depth: number, parent: number | null) {
    if (id === null) return
    const node = byId.get(id)!
    visit(node.left, depth + 1, id)
    placed.push({ id, value: node.value, x: MARGIN + column * X_GAP, y: MARGIN + depth * Y_GAP, parent })
    column += 1
    visit(node.right, depth + 1, id)
  }
  visit(tree.root, 0, null)
  const depth = Math.max(0, ...placed.map((p) => (p.y - MARGIN) / Y_GAP))
  return { nodes: placed, width: MARGIN * 2 + Math.max(column - 1, 0) * X_GAP, height: MARGIN * 2 + depth * Y_GAP }
}

/** A heap is stored in an array: the children of slot i are slots 2i+1 and 2i+2. */
export function heapAsTree(values: number[]): TreeData {
  return {
    root: values.length > 0 ? 0 : null,
    nodes: values.map((value, id) => ({
      id, value,
      left: 2 * id + 1 < values.length ? 2 * id + 1 : null,
      right: 2 * id + 2 < values.length ? 2 * id + 2 : null,
    })),
  }
}

export function TreeView({ step, tree, label }: { step: Step; tree?: TreeData; label: string }) {
  const data = tree ?? (step.data as TreeData)
  const { nodes, width, height } = layoutTree(data)
  const position = new Map(nodes.map((n) => [n.id, n]))
  if (nodes.length === 0) return <p className="empty tree-empty">(empty {label})</p>
  return (
    <svg className="tree" viewBox={`0 0 ${width} ${height}`} role="img"
      aria-label={`${label} with ${nodes.length} nodes: ${nodes.map((n) => n.value).join(', ')}`}
      style={{ maxWidth: width * 1.4 }}>
      {nodes.filter((n) => n.parent !== null).map((n) => {
        const parent = position.get(n.parent!)!
        return <line key={`e${n.id}`} x1={parent.x} y1={parent.y} x2={n.x} y2={n.y} className="edge" />
      })}
      {nodes.map((n) => (
        <g key={n.id} className="tree-node" data-mark={markFor(n.id, step.marks)}>
          <circle cx={n.x} cy={n.y} r={20} />
          <text x={n.x} y={n.y} textAnchor="middle" dominantBaseline="central">{n.value}</text>
        </g>
      ))}
    </svg>
  )
}

/** The heap as a tree, with the array it is really stored in underneath. */
export function HeapView({ step }: { step: Step }) {
  const values = step.data as number[]
  return (
    <div>
      <TreeView step={step} tree={heapAsTree(values)} label="heap" />
      <div className="linear queue heap-array" role="img" aria-label={`Heap array: ${values.join(', ')}`}>
        {values.map((value, i) => (
          <div className="slot" key={i} data-mark={markFor(i, step.marks)}>
            <div className="box">{value}</div>
            <span className="end">{i}</span>
          </div>
        ))}
      </div>
    </div>
  )
}
