import { useEffect, useState } from 'react'

export const BASE_DELAY_MS = 900

/** Step-through state: which step is showing, and whether it is playing by itself. */
export function usePlayer(stepCount: number, startAt = 0) {
  const last = Math.max(stepCount - 1, 0)
  const [index, setIndex] = useState(startAt)
  const [playing, setPlaying] = useState(false)
  const [speed, setSpeed] = useState(1)

  useEffect(() => {
    if (!playing) return
    const timer = setInterval(() => setIndex((i) => Math.min(i + 1, last)), BASE_DELAY_MS / speed)
    return () => clearInterval(timer)
  }, [playing, speed, last])

  useEffect(() => {
    if (playing && index >= last) setPlaying(false)
  }, [playing, index, last])

  return {
    index,
    last,
    playing,
    speed,
    setSpeed,
    atStart: index === 0,
    atEnd: index >= last,
    forward: () => setIndex((i) => Math.min(i + 1, last)),
    back: () => setIndex((i) => Math.max(i - 1, 0)),
    reset: () => {
      setPlaying(false)
      setIndex(0)
    },
    seek: (i: number) => setIndex(Math.min(Math.max(i, 0), last)),
    // Pressing play on the last step starts over, like a video player.
    toggle: () => {
      if (!playing && index >= last) setIndex(0)
      setPlaying((p) => !p)
    },
  }
}
