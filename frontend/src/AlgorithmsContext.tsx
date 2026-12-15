import { createContext, useContext, useEffect, useState, type ReactNode } from 'react'
import { listAlgorithms } from './api.ts'
import type { AlgorithmInfo } from './types.ts'

interface Value {
  algorithms: AlgorithmInfo[]
  error: string | null
  loading: boolean
}

const AlgorithmsContext = createContext<Value>({ algorithms: [], error: null, loading: true })

export const useAlgorithms = () => useContext(AlgorithmsContext)

export function AlgorithmsProvider({ children }: { children: ReactNode }) {
  const [value, setValue] = useState<Value>({ algorithms: [], error: null, loading: true })
  useEffect(() => {
    listAlgorithms()
      .then((algorithms) => setValue({ algorithms, error: null, loading: false }))
      .catch(() => setValue({ algorithms: [], error: 'Could not reach the server. Is the backend running?', loading: false }))
  }, [])
  return <AlgorithmsContext.Provider value={value}>{children}</AlgorithmsContext.Provider>
}
