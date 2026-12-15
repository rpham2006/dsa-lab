import { Link, useSearchParams } from 'react-router-dom'
import { useAlgorithms } from '../AlgorithmsContext.tsx'

const STRUCTURES = 'Data structures'

export function Home() {
  const { algorithms, error, loading } = useAlgorithms()
  // The tab lives in the address, so Back returns to the tab you were on.
  const [params] = useSearchParams()
  if (loading) return <p>Loading…</p>
  if (error) return <p role="alert" className="error">{error}</p>
  const structures = params.get('tab') === 'structures'
  const shown = algorithms.filter((a) => (a.topic === STRUCTURES) === structures)
  const topics = [...new Set(shown.map((a) => a.topic))]
  return (
    <div>
      <h1>Learn algorithms by watching them run</h1>
      <p className="lead">Pick one, type your own numbers, and step through it one move at a time.</p>
      <nav className="tabs" aria-label="Topics">
        <Link to="/" aria-current={structures ? undefined : 'page'}>Algorithms</Link>
        <Link to="/?tab=structures" aria-current={structures ? 'page' : undefined}>Data structures</Link>
      </nav>
      {topics.map((topic) => (
        <section key={topic} aria-label={topic}>
          {!structures && <h2>{topic}</h2>}
          <ul className="cards">
            {shown.filter((a) => a.topic === topic).map((a) => (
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
