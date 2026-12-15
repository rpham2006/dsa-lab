import { Link } from 'react-router-dom'
import { useAlgorithms } from '../AlgorithmsContext.tsx'

export function Home() {
  const { algorithms, error, loading } = useAlgorithms()
  if (loading) return <p>Loading…</p>
  if (error) return <p role="alert" className="error">{error}</p>
  const topics = [...new Set(algorithms.map((a) => a.topic))]
  return (
    <div>
      <h1>Learn algorithms by watching them run</h1>
      <p className="lead">Pick an algorithm, type your own numbers, and step through it one move at a time.</p>
      {topics.map((topic) => (
        <section key={topic} aria-label={topic}>
          <h2>{topic}</h2>
          <ul className="cards">
            {algorithms.filter((a) => a.topic === topic).map((a) => (
              <li key={a.id}>
                <Link to={`/algorithms/${a.id}`}>
                  <strong>{a.name}</strong>
                  <span>{a.description}</span>
                  <em>Time {a.time}</em>
                </Link>
              </li>
            ))}
          </ul>
        </section>
      ))}
    </div>
  )
}
