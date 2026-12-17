// Garde en mémoire l'utilisateur connecté et son jeton, pour toute l'application.
import { createContext, useCallback, useContext, useEffect, useState, type ReactNode } from 'react'
import { api, type User } from '../api'

const TOKEN_KEY = 'rag_token'

interface AuthState {
  user: User | null
  token: string | null
  loading: boolean // true pendant la vérification du jeton au démarrage
  login: (email: string, password: string) => Promise<void>
  register: (email: string, password: string, fullName: string) => Promise<void>
  logout: () => void
}

const AuthContext = createContext<AuthState | null>(null)

export function AuthProvider({ children }: { children: ReactNode }) {
  const [token, setToken] = useState<string | null>(() => localStorage.getItem(TOKEN_KEY))
  const [user, setUser] = useState<User | null>(null)
  // Si un jeton est déjà enregistré, on commence en "chargement" le temps de le vérifier
  const [loading, setLoading] = useState(() => localStorage.getItem(TOKEN_KEY) !== null)

  const logout = useCallback(() => {
    localStorage.removeItem(TOKEN_KEY)
    setToken(null)
    setUser(null)
  }, [])

  // À chaque changement de jeton : on demande à l'API qui est connecté.
  // Si le jeton est expiré ou faux, l'API répond 401 et on déconnecte.
  useEffect(() => {
    if (!token) return
    api
      .me(token)
      .then(setUser)
      .catch(logout)
      .finally(() => setLoading(false))
  }, [token, logout])

  const login = useCallback(async (email: string, password: string) => {
    const newToken = await api.login(email, password)
    localStorage.setItem(TOKEN_KEY, newToken)
    setLoading(true)
    setToken(newToken) // déclenche le useEffect ci-dessus, qui charge l'utilisateur
  }, [])

  const register = useCallback(
    async (email: string, password: string, fullName: string) => {
      await api.register(email, password, fullName)
      await login(email, password) // connexion automatique après l'inscription
    },
    [login],
  )

  return (
    <AuthContext.Provider value={{ user, token, loading, login, register, logout }}>{children}</AuthContext.Provider>
  )
}

// Raccourci utilisé par les composants : const { user, logout } = useAuth()
export function useAuth(): AuthState {
  const ctx = useContext(AuthContext)
  if (!ctx) throw new Error('useAuth doit être utilisé à l’intérieur de <AuthProvider>')
  return ctx
}