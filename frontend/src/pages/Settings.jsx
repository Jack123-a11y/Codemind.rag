import { useState } from 'react'
import { RefreshCw, Download, Trash2, Sun, Moon, Monitor, Loader2, AlertCircle, CircleCheck } from 'lucide-react'
import { reindexRepo, deleteRepo } from '../api.js'

export default function Settings({ repoName, onRepoDeleted, chatMessages }) {
  const [theme, setTheme] = useState('light')

  const [reindexStatus, setReindexStatus] = useState('idle') // idle | loading | done | error
  const [reindexResult, setReindexResult] = useState(null)
  const [reindexError, setReindexError] = useState('')

  const [confirmingDelete, setConfirmingDelete] = useState(false)
  const [deleteStatus, setDeleteStatus] = useState('idle') // idle | loading | error
  const [deleteError, setDeleteError] = useState('')

  async function handleReindex() {
    setReindexStatus('loading')
    setReindexError('')
    try {
      const data = await reindexRepo(repoName)
      setReindexResult(data)
      setReindexStatus('done')
    } catch (err) {
      setReindexStatus('error')
      setReindexError(err.response?.data?.detail || 'Re-index failed.')
    }
  }

  async function handleDelete() {
    setDeleteStatus('loading')
    setDeleteError('')
    try {
      await deleteRepo(repoName)
      onRepoDeleted()
    } catch (err) {
      setDeleteStatus('error')
      setDeleteError(err.response?.data?.detail || 'Delete failed.')
    }
  }

  function handleExportChat() {
    // Chat history only exists in this browser session right now - there's
    // no backend chat storage yet - so this exports what's currently
    // loaded, not a full server-side history across every session ever.
    const exportData = {
      repository: repoName,
      exported_at: new Date().toISOString(),
      messages: chatMessages || [],
    }

    const blob = new Blob([JSON.stringify(exportData, null, 2)], { type: 'application/json' })
    const url = URL.createObjectURL(blob)

    const link = document.createElement('a')
    link.href = url
    link.download = `${repoName || 'chat'}-history.json`
    document.body.appendChild(link)
    link.click()
    document.body.removeChild(link)
    URL.revokeObjectURL(url)
  }

  return (
    <div className="h-full w-full overflow-y-auto bg-canvas px-6 py-8">
      <div className="mx-auto max-w-2xl space-y-6">
        <div className="rounded-xl border border-line bg-canvas-surface shadow-sm">
          <button
            onClick={handleReindex}
            disabled={!repoName || reindexStatus === 'loading'}
            className="flex w-full items-center gap-3 px-5 py-4 text-left hover:bg-canvas-sunken disabled:opacity-50"
          >
            {reindexStatus === 'loading' ? (
              <Loader2 size={16} className="animate-spin text-ink-500" />
            ) : (
              <RefreshCw size={16} className="text-ink-500" />
            )}
            <div>
              <p className="text-[13px] font-medium text-ink-900">Re-index repository</p>
              <p className="text-[12px] text-ink-500">
                Pulls the latest commits and only re-embeds what changed
              </p>
            </div>
          </button>

          {reindexStatus === 'done' && reindexResult && (
            <div className="flex items-start gap-2 border-t border-line px-5 py-3 text-[12.5px] text-ink-700">
              <CircleCheck size={14} className="mt-0.5 flex-shrink-0 text-emerald-500" />
              <div>
                <p>{reindexResult.message}</p>
                {reindexResult.files_changed > 0 && (
                  <p className="mt-0.5 text-ink-500">{reindexResult.files_changed} file(s) changed</p>
                )}
              </div>
            </div>
          )}
          {reindexStatus === 'error' && (
            <div className="flex items-start gap-2 border-t border-line bg-red-50 px-5 py-3 text-[12.5px] text-red-600">
              <AlertCircle size={14} className="mt-0.5 flex-shrink-0" />
              {reindexError}
            </div>
          )}

          <div className="h-px bg-line" />
          <button
            onClick={handleExportChat}
            disabled={!chatMessages || chatMessages.length === 0}
            className="flex w-full items-center gap-3 px-5 py-4 text-left hover:bg-canvas-sunken disabled:opacity-50"
          >
            <Download size={16} className="text-ink-500" />
            <div>
              <p className="text-[13px] font-medium text-ink-900">Export chat history</p>
              <p className="text-[12px] text-ink-500">
                {chatMessages && chatMessages.length > 0
                  ? `Download ${chatMessages.length} message(s) from this session as JSON`
                  : 'No messages in this session yet'}
              </p>
            </div>
          </button>
        </div>

        <div className="rounded-xl border border-line bg-canvas-surface p-5 shadow-sm">
          <p className="mb-4 text-[14px] font-semibold text-ink-900">Models</p>
          <div className="space-y-4">
            <div>
              <label className="mb-1.5 block text-[11px] font-medium uppercase tracking-wide text-ink-500">
                Embedding model
              </label>
              <select className="w-full rounded-lg border border-line bg-canvas px-3 py-2.5 font-mono text-[13px] text-ink-900 focus:border-accent focus:outline-none">
                <option>all-mpnet-base-v2</option>
                <option>all-MiniLM-L6-v2</option>
              </select>
            </div>
            <div>
              <label className="mb-1.5 block text-[11px] font-medium uppercase tracking-wide text-ink-500">
                Language model
              </label>
              <select className="w-full rounded-lg border border-line bg-canvas px-3 py-2.5 font-mono text-[13px] text-ink-900 focus:border-accent focus:outline-none">
                <option>gemini-2.5-flash</option>
              </select>
            </div>
          </div>
        </div>

        <div className="rounded-xl border border-line bg-canvas-surface p-5 shadow-sm">
          <p className="mb-4 text-[14px] font-semibold text-ink-900">Appearance</p>
          <label className="mb-1.5 block text-[11px] font-medium uppercase tracking-wide text-ink-500">
            Theme
          </label>
          <div className="grid grid-cols-3 gap-2">
            {[
              { id: 'dark', label: 'Dark', icon: Moon },
              { id: 'light', label: 'Light', icon: Sun },
              { id: 'system', label: 'System', icon: Monitor },
            ].map((t) => {
              const Icon = t.icon
              const active = theme === t.id
              return (
                <button
                  key={t.id}
                  onClick={() => setTheme(t.id)}
                  className={`flex items-center justify-center gap-2 rounded-lg border px-3 py-2.5 text-[13px] font-medium transition-colors ${
                    active
                      ? 'border-accent bg-accent-soft text-accent'
                      : 'border-line text-ink-500 hover:border-line-strong'
                  }`}
                >
                  <Icon size={14} />
                  {t.label}
                </button>
              )
            })}
          </div>
        </div>

        <div className="rounded-xl border border-red-200 bg-red-50/40 p-5">
          <p className="mb-3 text-[14px] font-semibold text-red-600">Danger zone</p>

          {!confirmingDelete ? (
            <button
              onClick={() => setConfirmingDelete(true)}
              disabled={!repoName}
              className="flex items-center gap-2 rounded-lg border border-red-200 bg-white px-3.5 py-2 text-[13px] font-medium text-red-600 hover:bg-red-50 disabled:opacity-50"
            >
              <Trash2 size={14} />
              Delete index
            </button>
          ) : (
            <div className="space-y-2.5">
              <p className="text-[13px] text-red-700">
                This permanently deletes all indexed data and the cloned files for{' '}
                <span className="font-mono font-medium">{repoName}</span>. This can't be undone.
              </p>
              <div className="flex items-center gap-2">
                <button
                  onClick={handleDelete}
                  disabled={deleteStatus === 'loading'}
                  className="flex items-center gap-2 rounded-lg bg-red-600 px-3.5 py-2 text-[13px] font-medium text-white hover:bg-red-700 disabled:opacity-60"
                >
                  {deleteStatus === 'loading' && <Loader2 size={13} className="animate-spin" />}
                  Yes, delete permanently
                </button>
                <button
                  onClick={() => setConfirmingDelete(false)}
                  className="rounded-lg border border-line bg-white px-3.5 py-2 text-[13px] font-medium text-ink-700 hover:bg-canvas-sunken"
                >
                  Cancel
                </button>
              </div>
              {deleteStatus === 'error' && (
                <p className="flex items-center gap-1.5 text-[12.5px] text-red-600">
                  <AlertCircle size={13} />
                  {deleteError}
                </p>
              )}
            </div>
          )}
        </div>
      </div>
    </div>
  )
}
