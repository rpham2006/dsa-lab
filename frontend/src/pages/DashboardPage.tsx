import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { fetchProgress } from '../api.ts'
import { useAuth } from '../AuthContext.tsx'
import type { Progress } from '../types.ts'

export const percent = (value: number | null) => (value === null ? '–' : `${Math.round(value * 100)}%`)

export function DashboardPage() {
  const { user, loading } = useAuth()
  if (loading) return <p>Loading…</p>
  if (!user) {
    return (
      <p>
        <Link to="/login">Log in</Link> or <Link to="/register">create an account</Link> to see your progress.
      </p>
    )
  }
  return <Dashboard />
}

function Dashboard() {
  const [progress, setProgress] = useState<Progress | null>(null)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    fetchProgress().then(setProgress).catch((e: Error) => setError(e.message))
  }, [])

  if (error) return <p role="alert" className="error">{error}</p>
  if (!progress) return <p>Loading…</p>
  const { totals, algorithms, weak_spots: weak, recent } = progress
  const nameOf = (id: string) => algorithms.find((a) => a.id === id)!.name

  return (
    <div>
      <h1>Your progress</h1>
      <div className="stats">
        <div><strong>{totals.viewed} / {totals.algorithms}</strong><span>algorithms watched</span></div>
        <div><strong>{totals.mastered}</strong><span>mastered (3 right, 70% or better)</span></div>
        <div><strong>{totals.attempts}</strong><span>quiz questions answered</span></div>
        <div><strong>{percent(totals.accuracy)}</strong><span>quiz accuracy</span></div>
      </div>

      <h2>Practise next</h2>
      {weak.length === 0 ? (
        <p className="lead">Nothing is holding you back yet. Weak spots appear after 3 quiz answers that are mostly wrong.</p>
      ) : (
        <ul className="weak">
          {weak.map((id) => (
            <li key={id}>
              <Link to={`/quiz/${id}`}>{nameOf(id)}</Link> — try the visualizer first: <Link to={`/algorithms/${id}`}>watch it again</Link>
            </li>
          ))}
        </ul>
      )}

      <h2>All algorithms</h2>
      <table className="progress">
        <thead>
          <tr><th>Algorithm</th><th>Watched</th><th>Quiz answers</th><th>Accuracy</th><th></th></tr>
        </thead>
        <tbody>
          {algorithms.map((a) => (
            <tr key={a.id}>
              <td><Link to={`/algorithms/${a.id}`}>{a.name}</Link></td>
              <td>{a.viewed ? 'Yes' : 'Not yet'}</td>
              <td>{a.correct} of {a.attempts}</td>
              <td>{percent(a.accuracy)}</td>
              <td>{a.mastered && <span className="badge">Mastered</span>}</td>
            </tr>
          ))}
        </tbody>
      </table>

      <h2>Recent answers</h2>
      {recent.length === 0 ? (
        <p className="lead">No quiz answers yet.</p>
      ) : (
        <ol>
          {recent.map((r, i) => (
            <li key={i}>{r.name}: {r.correct ? 'right' : 'wrong'} <small>({new Date(r.when + 'Z').toLocaleString()})</small></li>
          ))}
        </ol>
      )}
    </div>
  )
}
