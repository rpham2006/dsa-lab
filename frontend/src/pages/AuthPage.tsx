import { useState, type FormEvent } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { useAuth } from '../AuthContext.tsx'

export function AuthPage({ mode }: { mode: 'login' | 'register' }) {
  const { user, authenticate } = useAuth()
  const navigate = useNavigate()
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [error, setError] = useState<string | null>(null)
  const [busy, setBusy] = useState(false)
  const signingUp = mode === 'register'

  if (user) return <p>You are logged in as {user.email}.</p>

  async function submit(event: FormEvent) {
    event.preventDefault()
    setBusy(true)
    try {
      await authenticate(mode, email, password)
      navigate('/')
    } catch (e) {
      setError((e as Error).message)
      setBusy(false)
    }
  }

  return (
    <form className="auth" onSubmit={submit}>
      <h1>{signingUp ? 'Create an account' : 'Log in'}</h1>
      <p className="lead">Accounts save which algorithms you have watched and how your quizzes go.</p>
      <label>
        Email
        <input type="email" autoComplete="email" required value={email} onChange={(e) => setEmail(e.target.value)} />
      </label>
      <label>
        Password
        <input
          type="password"
          autoComplete={signingUp ? 'new-password' : 'current-password'}
          required
          aria-describedby={signingUp ? 'password-hint' : undefined}
          value={password}
          onChange={(e) => setPassword(e.target.value)}
        />
      </label>
      {signingUp && <small id="password-hint">Use at least 10 characters.</small>}
      <button type="submit" disabled={busy}>{signingUp ? 'Sign up' : 'Log in'}</button>
      {error && <p role="alert" className="error">{error}</p>}
      <p>
        {signingUp ? (
          <>Already have an account? <Link to="/login">Log in</Link></>
        ) : (
          <>New here? <Link to="/register">Create an account</Link></>
        )}
      </p>
    </form>
  )
}
