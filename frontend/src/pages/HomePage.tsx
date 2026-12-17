// Écran principal (utilisateur connecté) : barre du haut + documents à gauche + chat à droite.
import { useAuth } from '../auth/AuthContext'
import { DocumentPanel } from '../components/DocumentPanel'
import { Chat } from '../components/Chat'

export function HomePage() {
  const { user, logout } = useAuth()

  return (
    <div className="app">
      <header className="topbar">
        <strong>Assistant documentaire</strong>
        <div>
          <span className="muted">{user?.full_name || user?.email}</span>
          <button type="button" onClick={logout}>
            Se déconnecter
          </button>
        </div>
      </header>

      <div className="layout">
        <DocumentPanel />
                <Chat />
      </div>
    </div>
  )
}