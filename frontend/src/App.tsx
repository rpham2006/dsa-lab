import { Link, Route, Routes } from 'react-router-dom'
import { AlgorithmsProvider } from './AlgorithmsContext.tsx'
import { AuthProvider, useAuth } from './AuthContext.tsx'
import { DashboardPage } from './pages/DashboardPage.tsx'
import { AlgorithmPage } from './pages/AlgorithmPage.tsx'
import { AuthPage } from './pages/AuthPage.tsx'
import { Home } from './pages/Home.tsx'
import { QuizPage } from './pages/QuizPage.tsx'

function Nav() {
  const { user, loading, logout } = useAuth()
  if (loading) return null
  return (
    <nav aria-label="Account">
      {user ? (
        <>
          <Link to="/dashboard">Dashboard</Link>
          <span className="who">{user.email}</span>
          <button onClick={() => void logout()}>Log out</button>
        </>
      ) : (
        <>
          <Link to="/login">Log in</Link>
          <Link to="/register">Sign up</Link>
        </>
      )}
    </nav>
  )
}

export function App() {
  return (
    <AuthProvider>
      <AlgorithmsProvider>
        <header className="top">
          <Link to="/" className="brand">DSA Lab</Link>
          <Nav />
        </header>
        <main>
          <Routes>
            <Route path="/" element={<Home />} />
            <Route path="/algorithms/:id" element={<AlgorithmPage />} />
            <Route path="/dashboard" element={<DashboardPage />} />
            <Route path="/quiz/:id" element={<QuizPage />} />
            <Route path="/login" element={<AuthPage mode="login" />} />
            <Route path="/register" element={<AuthPage mode="register" />} />
            <Route path="*" element={<p role="alert" className="error">Page not found.</p>} />
          </Routes>
        </main>
      </AlgorithmsProvider>
    </AuthProvider>
  )
}
