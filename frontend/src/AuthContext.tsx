import { createContext, useCallback, useContext, useEffect, useMemo, useState, type ReactNode } from 'react'
import { fetchMe, sendCredentials, sendLogout, type User } from './api.ts'

interface Value {
  user: User | null
  loading: boolean
  authenticate: (mode: 'login' | 'register', email: string, password: string) => Promise<void>
  logout: () => Promise<void>
}

const AuthContext = createContext<Value>({
  user: null,
  loading: true,
  authenticate: async () => {},
  logout: async () => {},
})

export const useAuth = () => useContext(AuthContext)

export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<User | null>(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    fetchMe()
      .then((reply) => setUser(reply.user))
      .catch(() => setUser(null))
      .finally(() => setLoading(false))
  }, [])

  const authenticate = useCallback(async (mode: 'login' | 'register', email: string, password: string) => {
    const reply = await sendCredentials(mode, email, password)
    setUser(reply.user)
  }, [])

  const logout = useCallback(async () => {
    await sendLogout()
    setUser(null)
  }, [])

  const value = useMemo(() => ({ user, loading, authenticate, logout }), [user, loading, authenticate, logout])
  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>
}
