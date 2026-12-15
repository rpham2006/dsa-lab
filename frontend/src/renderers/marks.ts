import type { Id, Step } from '../types.ts'

/** Mark names, in the order that decides which colour wins when an item has several. */
export const MARK_ORDER = [
  'found', 'new', 'removed', 'current', 'cycle', 'swap', 'compare', 'visit', 'hash', 'top', 'front',
  'pivot', 'min', 'write', 'frontier', 'sorted', 'visited', 'range',
] as const

export function markFor(id: Id, marks: Step['marks']): string {
  return MARK_ORDER.find((name) => marks[name]?.includes(id)) ?? 'none'
}
