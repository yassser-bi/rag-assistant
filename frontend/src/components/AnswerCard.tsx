// Une réponse de l'assistant : texte avec citations [n] cliquables + liste des sources.
import { useState } from 'react'
import type { AskResponse } from '../api'

// Découpe le texte pour transformer chaque "[2]" en bouton qui met en avant la source 2
function withCitations(text: string, onCite: (n: number) => void, available: Set<number>) {
  return text.split(/(\[\d+\])/g).map((part, i) => {
    const match = part.match(/^\[(\d+)\]$/)
    if (match && available.has(Number(match[1]))) {
      const n = Number(match[1])
      return (
        <button key={i} type="button" className="cite" onClick={() => onCite(n)} aria-label={`Voir la source ${n}`}>
          {n}
        </button>
      )
    }
    return <span key={i}>{part}</span>
  })
}

// Score entre 0 et 1 -> pourcentage lisible
const formatScore = (score: number) => (score < 0.01 ? '< 1 %' : `${Math.round(score * 100)} %`)

export function AnswerCard({ data }: { data: AskResponse }) {
  const [active, setActive] = useState<number | null>(null)
  const available = new Set(data.sources.map((s) => s.index))

  return (
    <div className="answer">
      <p className="answer-text">{withCitations(data.answer, setActive, available)}</p>

      {data.sources.length > 0 && (
        <div className="sources">
          <p className="muted small">
            {data.sources.length} sources · {(data.latency_ms / 1000).toFixed(1)} s
          </p>
          <ol>
            {data.sources.map((s) => (
              <li key={s.index} className={active === s.index ? 'active' : ''}>
                <div className="source-head">
                  <span className="source-num">{s.index}</span>
                  <strong>{s.source}</strong>
                  <span className="muted small">
                    {s.page != null && `p. ${s.page} · `}pertinence {formatScore(s.score)}
                  </span>
                </div>
                <blockquote>{s.excerpt.trim()}</blockquote>
              </li>
            ))}
          </ol>
        </div>
      )}
    </div>
  )
}