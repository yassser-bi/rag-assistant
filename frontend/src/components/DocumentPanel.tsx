// Panneau gauche : liste des documents indexés + ajout d'un document.
import { useCallback, useEffect, useRef, useState } from 'react'
import { api, ApiError, type IndexedDocument } from '../api'
import { useAuth } from '../auth/AuthContext'

const ACCEPTED = ['.pdf', '.md', '.txt']

type UploadState =
  | { kind: 'idle' }
  | { kind: 'uploading'; filename: string }
  | { kind: 'done'; message: string }
  | { kind: 'error'; message: string }

export function DocumentPanel() {
  const { token, logout } = useAuth()
  const [documents, setDocuments] = useState<IndexedDocument[]>([])
  const [listError, setListError] = useState<string | null>(null)
  const [upload, setUpload] = useState<UploadState>({ kind: 'idle' })
  const [dragging, setDragging] = useState(false)
  const inputRef = useRef<HTMLInputElement>(null)

  // Erreur commune : un 401 veut dire session expirée -> retour à la page de connexion
  const handleError = useCallback(
    (err: unknown) => {
      if (err instanceof ApiError && err.status === 401) logout()
      return (err as Error).message
    },
    [logout],
  )

  const loadDocuments = useCallback(async () => {
    try {
      setDocuments(await api.documents(token!))
      setListError(null)
    } catch (err) {
      setListError(handleError(err))
    }
  }, [token, handleError])

  // Au premier affichage : on charge la liste
  useEffect(() => {
    loadDocuments()
  }, [loadDocuments])

  async function handleFile(file: File) {
    const ext = file.name.slice(file.name.lastIndexOf('.')).toLowerCase()
    if (!ACCEPTED.includes(ext)) {
      setUpload({ kind: 'error', message: `Format non accepté (${ACCEPTED.join(', ')})` })
      return
    }
    setUpload({ kind: 'uploading', filename: file.name })
    try {
      const res = await api.ingest(file, token!)
      setUpload({ kind: 'done', message: `${res.filename} indexé (${res.chunks_indexed} extraits)` })
      await loadDocuments() // la liste se met à jour avec le nouveau document
    } catch (err) {
      setUpload({ kind: 'error', message: handleError(err) })
    } finally {
      if (inputRef.current) inputRef.current.value = '' // permet de renvoyer le même fichier
    }
  }

  return (
    <aside className="panel">
      <section>
        <h2>Ajouter un document</h2>
        <label
          className={`dropzone${dragging ? ' dragging' : ''}`}
          onDragOver={(e) => {
            e.preventDefault() // sans ça, le navigateur ouvrirait le fichier au lieu de le déposer
            setDragging(true)
          }}
          onDragLeave={() => setDragging(false)}
          onDrop={(e) => {
            e.preventDefault()
            setDragging(false)
            const file = e.dataTransfer.files[0]
            if (file) handleFile(file)
          }}
        >
          <input
            ref={inputRef}
            type="file"
            accept={ACCEPTED.join(',')}
            aria-label="Choisir un fichier"
            disabled={upload.kind === 'uploading'}
            onChange={(e) => {
              const file = e.target.files?.[0]
              if (file) handleFile(file)
            }}
          />
          <strong>Glisser un fichier ici</strong>
          <span className="muted">ou cliquer · PDF, Markdown, TXT</span>
        </label>
        {upload.kind === 'uploading' && <p className="note">Indexation de {upload.filename}…</p>}
        {upload.kind === 'done' && <p className="note ok">{upload.message}</p>}
        {upload.kind === 'error' && (
          <p className="note error" role="alert">
            {upload.message}
          </p>
        )}
      </section>

      <section>
        <h2>
          Documents indexés <span className="count">{documents.length}</span>
        </h2>
        {listError && (
          <p className="note error" role="alert">
            {listError}
          </p>
        )}
        {documents.length === 0 && !listError ? (
          <p className="muted">Aucun document pour l'instant.</p>
        ) : (
          <ul className="doc-list">
            {documents.map((d) => (
              <li key={d.source}>
                <span className="doc-name">{d.source}</span>
                <span className="muted">
                  {d.chunks} extrait{d.chunks > 1 ? 's' : ''}
                </span>
              </li>
            ))}
          </ul>
        )}
      </section>
    </aside>
  )
}