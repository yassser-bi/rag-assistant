// Toutes les requêtes vers l'API FastAPI passent par ce fichier.
const API_URL = import.meta.env.VITE_API_URL ?? 'http://localhost:9000'

// ---------- Types (copies des schémas Pydantic de l'API) ----------
export interface Health {
  status: string
  llm_model: string
  embedding_model: string
}

export interface User {
  id: number
  email: string
  full_name: string | null
  is_active: boolean
  created_at: string
}

interface Token {
  access_token: string
  token_type: string
}

export interface Source {
  index: number
  source: string
  page: number | null
  score: number
  excerpt: string
}

export interface AskResponse {
  answer: string
  sources: Source[]
  latency_ms: number
}

export interface IndexedDocument {
  source: string
  chunks: number
}

export interface IngestResponse {
  filename: string
  chunks_indexed: number
}

// ---------- Gestion des erreurs ----------
export class ApiError extends Error {
  status: number
  constructor(status: number, message: string) {
    super(message)
    this.status = status
  }
}

// FastAPI renvoie {"detail": "message"} ou, pour une erreur de validation (422), {"detail": [{msg: ...}, ...]}
async function errorMessage(res: Response): Promise<string> {
  try {
    const body = await res.json()
    if (typeof body.detail === 'string') return body.detail
    if (Array.isArray(body.detail)) return body.detail.map((d: { msg: string }) => d.msg).join(' · ')
  } catch {
    /* réponse non JSON */
  }
  return `Erreur ${res.status}`
}

// Fonction commune : ajoute le jeton s'il y en a un, et transforme les erreurs HTTP en exceptions
async function request<T>(path: string, init: RequestInit = {}, token?: string | null): Promise<T> {
  const headers = new Headers(init.headers)
  if (token) headers.set('Authorization', `Bearer ${token}`)

  const res = await fetch(`${API_URL}${path}`, { ...init, headers })
  if (!res.ok) throw new ApiError(res.status, await errorMessage(res))
  return res.json() as Promise<T>
}

// ---------- Endpoints ----------
export const api = {
  health: () => request<Health>('/health'),

  register: (email: string, password: string, fullName: string) =>
    request<User>('/auth/register', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ email, password, full_name: fullName || null }),
    }),

  // /auth/login attend un formulaire (standard OAuth2), pas du JSON
  login: async (email: string, password: string) => {
    const form = new URLSearchParams({ username: email, password })
    const res = await request<Token>('/auth/login', { method: 'POST', body: form })
    return res.access_token
  },

  me: (token: string) => request<User>('/auth/me', {}, token),

    

  // ----- Service RAG (jeton obligatoire) -----
  documents: (token: string) => request<IndexedDocument[]>('/rag/documents', {}, token),

  ingest: (file: File, token: string) => {
    const form = new FormData() // envoi de fichier : format multipart, comme un <form> HTML
    form.append('file', file)
    return request<IngestResponse>('/rag/ingest', { method: 'POST', body: form }, token)
  },
  ask: (question: string, topK: number, token: string) =>
    request<AskResponse>(
      '/rag/ask',
      {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ question, top_k: topK }),
      },
      token,
    ),
}

