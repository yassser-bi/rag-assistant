import { useAuth } from './auth/AuthContext'
import { HomePage } from './pages/HomePage'
import { LoginPage } from './pages/LoginPage'

export default function App() {
  const { user, loading } = useAuth()

  if (loading) return <p className="center muted">Chargement…</p>

  // Pas connecté : on n'affiche QUE la page de connexion
  return user ? <HomePage /> : <LoginPage />
}