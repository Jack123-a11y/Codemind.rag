import { useState } from 'react'
import ReactMarkdown from 'react-markdown'
import { X, FileText, TestTube2, Bug, Loader2, AlertCircle, FileCode2 } from 'lucide-react'
import { generateDocs, generateTests, explainBug } from '../api.js'

const TABS = [
  { id: 'docs', label: 'Generate docs', icon: FileText },
  { id: 'tests', label: 'Generate tests', icon: TestTube2 },
  { id: 'bug', label: 'Explain a bug', icon: Bug },
]

export default function ToolsPanel({ repoName, onClose }) {
  const [activeTab, setActiveTab] = useState('docs')
  const [filePath, setFilePath] = useState('')
  const [errorMessage, setErrorMessage] = useState('')
  const [status, setStatus] = useState('idle') // idle | loading | error | done
  const [error, setError] = useState('')
  const [result, setResult] = useState(null)

  function switchTab(tab) {
    setActiveTab(tab)
    setStatus('idle')
    setResult(null)
    setError('')
  }

  async function handleRun() {
    setStatus('loading')
    setError('')
    try {
      if (activeTab === 'docs') {
        const data = await generateDocs(repoName, filePath.trim())
        setResult({ type: 'docs', content: data.documentation })
      } else if (activeTab === 'tests') {
        const data = await generateTests(repoName, filePath.trim())
        setResult({ type: 'tests', content: data.tests, styleRef: data.used_style_reference })
      } else {
        const data = await explainBug(repoName, errorMessage.trim())
        setResult({ type: 'bug', content: data.diagnosis, sources: data.sources })
      }
      setStatus('done')
    } catch (err) {
      setStatus('error')
      setError(err.response?.data?.detail || 'Something went wrong running that.')
    }
  }

  const canRun = activeTab === 'bug' ? errorMessage.trim().length > 0 : filePath.trim().length > 0

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-ink-900/40 px-6">
      <div className="flex max-h-[85vh] w-full max-w-2xl flex-col rounded-xl border border-line bg-canvas-surface shadow-panel">
        <div className="flex items-center justify-between border-b border-line px-5 py-3.5">
          <p className="text-[14px] font-semibold text-ink-900">Repo tools</p>
          <button
            onClick={onClose}
            aria-label="Close"
            className="rounded-md p-1 text-ink-500 hover:bg-canvas-sunken hover:text-ink-900"
          >
            <X size={18} />
          </button>
        </div>

        <div className="flex gap-1 border-b border-line px-5 pt-3">
          {TABS.map((tab) => {
            const Icon = tab.icon
            const active = activeTab === tab.id
            return (
              <button
                key={tab.id}
                onClick={() => switchTab(tab.id)}
                className={`flex items-center gap-1.5 rounded-t-lg px-3 py-2 text-[13px] font-medium ${
                  active
                    ? 'border-b-2 border-accent text-accent'
                    : 'text-ink-500 hover:text-ink-900'
                }`}
              >
                <Icon size={14} />
                {tab.label}
              </button>
            )
          })}
        </div>

        <div className="flex-1 overflow-auto p-5">
          {activeTab !== 'bug' ? (
            <div className="flex items-center gap-2 rounded-lg border border-line bg-canvas px-3 py-2.5">
              <FileCode2 size={15} className="flex-shrink-0 text-ink-300" />
              <input
                value={filePath}
                onChange={(e) => setFilePath(e.target.value)}
                placeholder="e.g. app/models.py — copy an exact path from a chat citation"
                className="w-full bg-transparent font-mono text-[13px] text-ink-900 placeholder:text-ink-300 focus:outline-none"
              />
            </div>
          ) : (
            <textarea
              value={errorMessage}
              onChange={(e) => setErrorMessage(e.target.value)}
              placeholder="Paste the error message or stack trace…"
              rows={4}
              className="w-full resize-none rounded-lg border border-line bg-canvas px-3 py-2.5 font-mono text-[13px] text-ink-900 placeholder:text-ink-300 focus:border-accent focus:outline-none"
            />
          )}

          <button
            onClick={handleRun}
            disabled={!canRun || status === 'loading'}
            className="mt-3 flex items-center gap-2 rounded-lg bg-accent px-4 py-2 text-[13px] font-medium text-white hover:bg-accent-hover disabled:opacity-50"
          >
            {status === 'loading' && <Loader2 size={14} className="animate-spin" />}
            {status === 'loading' ? 'Working…' : 'Run'}
          </button>

          {status === 'error' && (
            <div className="mt-4 flex items-start gap-2 rounded-lg border border-red-200 bg-red-50 px-3 py-2.5 text-[13px] text-red-600">
              <AlertCircle size={14} className="mt-0.5 flex-shrink-0" />
              {error}
            </div>
          )}

          {status === 'done' && result && (
            <div className="mt-5 border-t border-line pt-4">
              {result.type === 'tests' && result.styleRef && (
                <p className="mb-3 text-[12px] text-ink-500">
                  Matched style from <span className="font-mono text-ink-700">{result.styleRef}</span>
                </p>
              )}

              {result.type === 'tests' ? (
                <pre className="overflow-auto rounded-lg bg-ink-900 p-3.5 font-mono text-[12.5px] leading-relaxed text-white/90">
                  {result.content}
                </pre>
              ) : (
                <div className="prose-sm text-[13px] leading-relaxed text-ink-900">
                  <ReactMarkdown>{result.content}</ReactMarkdown>
                </div>
              )}

              {result.type === 'bug' && result.sources?.length > 0 && (
                <div className="mt-3 flex flex-wrap gap-1.5">
                  {result.sources.map((s, i) => (
                    <span
                      key={i}
                      className="inline-flex items-center gap-1.5 rounded-md border border-line bg-canvas-sunken px-2.5 py-1 font-mono text-[12px] text-ink-700"
                    >
                      <FileCode2 size={12} className="text-signal" />
                      {s.file}:{s.start_line}-{s.end_line}
                    </span>
                  ))}
                </div>
              )}
            </div>
          )}
        </div>
      </div>
    </div>
  )
}
