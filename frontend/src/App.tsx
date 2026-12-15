import { Link, Route, Routes } from 'react-router-dom'
import { AlgorithmsProvider } from './AlgorithmsContext.tsx'
import { AlgorithmPage } from './pages/AlgorithmPage.tsx'
import { Home } from './pages/Home.tsx'

export function App() {
  return (
    <AlgorithmsProvider>
      <header className="top">
        <Link to="/" className="brand">DSA Lab</Link>
      </header>
      <main>
        <Routes>
          <Route path="/" element={<Home />} />
          <Route path="/algorithms/:id" element={<AlgorithmPage />} />
          <Route path="*" element={<p role="alert" className="error">Page not found.</p>} />
        </Routes>
      </main>
    </AlgorithmsProvider>
  )
}
