// Zone de discussion : fil des questions/réponses + saisie.
import { useEffect, useRef, useState } from 'react'
import { api, ApiError, type AskResponse } from '../api'
import { useAuth } from '../auth/AuthContext'
import { AnswerCard } from './AnswerCard'

type Message =
  | { id: number; role: 'user'; text: string }
  | { id: number; role: 'assistant'; data: AskResponse }
  | { id: number; role: 'error'; text: string }

const EXAMPLES = ['Combien de jours de congés peut-on reporter ?', 'Combien de jours de télétravail par semaine ?']

export function Chat() {
  const { token, logout } = useAuth()
  const [messages, setMessages] = useState<Message[]>([])
  const [question, setQuestion] = useState('')
  const [topK, setTopK] = useState(4)
  const [loading, setLoading] = useState(false)
  const nextId = useRef(0)
  const endRef = useRef<HTMLDivElement>(null)

  // À chaque nouveau message : on fait défiler jusqu'en bas
  useEffect(() => {
    endRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages, loading])

  async function send(text: string) {
    const q = text.trim()
    if (q.length < 3 || loading) return
    setMessages((m) => [...m, { id: nextId.current++, role: 'user', text: q }])
    setQuestion('')
    setLoading(true)
    try {
      const data = await api.ask(q, topK, token!)
      setMessages((m) => [...m, { id: nextId.current++, role: 'assistant', data }])
    } catch (err) {
      if (err instanceof ApiError && err.status === 401) logout()
      setMessages((m) => [...m, { id: nextId.current++, role: 'error', text: (err as Error).message }])
    } finally {
      setLoading(false)
    }
  }

  return (
    <main className="chat">
      <div className="thread" aria-live="polite">
        {messages.length === 0 && (
          <div className="empty">
            <h2>Posez une question à vos documents</h2>
            <p className="muted">Chaque réponse s'appuie uniquement sur les documents indexés et cite ses sources.</p>
            <div className="examples">
              {EXAMPLES.map((ex) => (
                <button key={ex} type="button" onClick={() => send(ex)}>
                  {ex}
                </button>
              ))}
            </div>
          </div>
        )}

        {messages.map((m) =>
          m.role === 'user' ? (
            <div key={m.id} className="msg user">
              {m.text}
            </div>
          ) : m.role === 'assistant' ? (
            <div key={m.id} className="msg assistant">
              <AnswerCard data={m.data} />
            </div>
          ) : (
            <div key={m.id} className="msg error" role="alert">
              {m.text}
            </div>
          ),
        )}
        {loading && <div className="msg assistant pending">Recherche dans les documents…</div>}
        <div ref={endRef} />
      </div>

      <form
        className="composer"
        onSubmit={(e) => {
          e.preventDefault()
          send(question)
        }}
      >
        <textarea
          value={question}
          onChange={(e) => setQuestion(e.target.value)}
          onKeyDown={(e) => {
            // Entrée = envoyer, Maj+Entrée = nouvelle ligne
            if (e.key === 'Enter' && !e.shiftKey) {
              e.preventDefault()
              send(question)
            }
          }}
          placeholder="Votre question…"
          aria-label="Question"
          rows={2}
          maxLength={2000}
        />
        <div className="composer-actions">
          <label className="topk">
            Extraits
            <select value={topK} onChange={(e) => setTopK(Number(e.target.value))}>
              {[2, 3, 4, 6, 8].map((k) => (
                <option key={k} value={k}>
                  {k}
                </option>
              ))}
            </select>
          </label>
          <button type="submit" className="primary" disabled={loading || question.trim().length < 3}>
            Envoyer
          </button>
        </div>
      </form>
    </main>
  )
}