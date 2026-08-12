import { useEffect, useRef, useState } from 'react'
import { X, Network, Loader2, AlertCircle } from 'lucide-react'
import { getArchitectureDiagram } from '../api.js'

export default function ArchitecturePanel({ repoName, onClose }) {
  const [status, setStatus] = useState('loading') // loading | error | done
  const [error, setError] = useState('')
  const [svg, setSvg] = useState('')
  const renderIdRef = useRef(`architecture-${Math.random().toString(36).slice(2)}`)

  useEffect(() => {
    let cancelled = false

    async function load() {
      setStatus('loading')
      try {
        // Dynamic import: mermaid ships every diagram type (gantt, sequence,
        // C4...) by default and is ~1.6MB - loading it eagerly at app
        // startup would slow down every screen, not just this one. This
        // way it's only fetched the moment someone opens this panel.
        const { default: mermaid } = await import('mermaid')
        mermaid.initialize({ startOnLoad: false, theme: 'neutral', securityLevel: 'loose' })

        const data = await getArchitectureDiagram(repoName)

        if (!data.mermaid || !data.mermaid.includes('-->')) {
          if (!cancelled) {
            setStatus('error')
            setError('No import relationships were found between files in this repository.')
          }
          return
        }

        const { svg: renderedSvg } = await mermaid.render(renderIdRef.current, data.mermaid)
        if (!cancelled) {
          setSvg(renderedSvg)
          setStatus('done')
        }
      } catch (err) {
        if (!cancelled) {
          setStatus('error')
          setError(err.response?.data?.detail || 'Could not generate the architecture diagram.')
        }
      }
    }

    load()
    return () => {
      cancelled = true
    }
  }, [repoName])

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-ink-900/40 px-6">
      <div className="flex max-h-[85vh] w-full max-w-3xl flex-col rounded-xl border border-line bg-canvas-surface shadow-panel">
        <div className="flex items-center justify-between border-b border-line px-5 py-3.5">
          <div className="flex items-center gap-2">
            <Network size={16} className="text-accent" />
            <p className="text-[14px] font-semibold text-ink-900">Project architecture</p>
            <span className="font-mono text-[12px] text-ink-500">{repoName}</span>
          </div>
          <button
            onClick={onClose}
            aria-label="Close"
            className="rounded-md p-1 text-ink-500 hover:bg-canvas-sunken hover:text-ink-900"
          >
            <X size={18} />
          </button>
        </div>

        <div className="flex-1 overflow-auto p-5">
          {status === 'loading' && (
            <div className="flex items-center justify-center gap-2 py-16 text-[13px] text-ink-500">
              <Loader2 size={16} className="animate-spin" />
              Building the dependency graph…
            </div>
          )}
          {status === 'error' && (
            <div className="flex flex-col items-center justify-center gap-2 py-16 text-center">
              <AlertCircle size={22} className="text-red-500" />
              <p className="text-[13px] text-ink-500">{error}</p>
            </div>
          )}
          {status === 'done' && (
            <div className="flex justify-center" dangerouslySetInnerHTML={{ __html: svg }} />
          )}
        </div>
      </div>
    </div>
  )
}
