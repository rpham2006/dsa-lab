import { useCallback, useEffect, useRef, useState } from 'react'
import { Link, useParams } from 'react-router-dom'
import { answerQuiz, startQuiz } from '../api.ts'
import { useAlgorithms } from '../AlgorithmsContext.tsx'
import { useAuth } from '../AuthContext.tsx'
import { Player } from '../components/Player.tsx'
import { StepView } from '../renderers/StepView.tsx'
import type { AnswerResult, Question } from '../types.ts'

export function QuizPage() {
  const { id } = useParams()
  const { algorithms, loading } = useAlgorithms()
  const algorithm = algorithms.find((a) => a.id === id)
  if (loading) return <p>Loading…</p>
  if (!algorithm) return <p role="alert" className="error">We do not have that algorithm.</p>
  return <Quiz key={algorithm.id} id={algorithm.id} name={algorithm.name} />
}

function Quiz({ id, name }: { id: string; name: string }) {
  const { user } = useAuth()
  const [question, setQuestion] = useState<Question | null>(null)
  const [result, setResult] = useState<AnswerResult | null>(null)
  const [picked, setPicked] = useState<number | null>(null)
  const [error, setError] = useState<string | null>(null)
  const [score, setScore] = useState({ right: 0, total: 0 })
  const started = useRef(false)

  const next = useCallback(async () => {
    setResult(null)
    setPicked(null)
    try {
      setQuestion(await startQuiz(id))
      setError(null)
    } catch (e) {
      setError((e as Error).message)
    }
  }, [id])

  useEffect(() => {
    if (started.current) return
    started.current = true
    void next()
  }, [next])

  async function choose(choice: number) {
    setPicked(choice)
    try {
      const reply = await answerQuiz(question!.token, choice)
      setResult(reply)
      setScore((s) => ({ right: s.right + (reply.correct ? 1 : 0), total: s.total + 1 }))
    } catch (e) {
      setError((e as Error).message)
      setPicked(null)
    }
  }

  return (
    <div>
      <h1>Quiz: {name}</h1>
      <p className="lead">
        Watch the steps so far, then predict what happens next. <Link to={`/algorithms/${id}`}>Back to the visualizer</Link>
      </p>
      {!user && <p className="facts">Log in to save your results. You can still practise without an account.</p>}
      <p className="facts" aria-live="polite">Score this visit: {score.right} of {score.total}</p>
      {error && <p role="alert" className="error">{error}</p>}
      {question && (
        <section aria-label="Question">
          <Player key={question.token} steps={question.steps} startAt={question.steps.length - 1} />
          <h2 className="prompt">{question.prompt}</h2>
          <div className="choices" role="group" aria-label="Choices">
            {question.choices.map((choice, i) => (
              <button
                key={choice}
                disabled={result !== null || picked !== null}
                data-state={result === null ? undefined : i === result.answer ? 'right' : i === picked ? 'wrong' : undefined}
                onClick={() => void choose(i)}
              >
                {choice}
              </button>
            ))}
          </div>
          {result && (
            <div role="status" className="result">
              <p className={result.correct ? 'right' : 'wrong'}>
                {result.correct ? 'Correct!' : 'Not quite.'} {result.explanation}
              </p>
              <StepView step={result.next_step} />
              {!result.recorded && <p className="facts">This answer was not saved because you are not logged in.</p>}
              <button className="primary" onClick={() => void next()}>Next question</button>
            </div>
          )}
        </section>
      )}
    </div>
  )
}
