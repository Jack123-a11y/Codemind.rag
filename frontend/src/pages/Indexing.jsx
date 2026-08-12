import { useEffect, useState, useRef } from 'react'
import { Clock, Zap, AlertCircle, Check } from 'lucide-react'
import { indexRepo } from '../api.js'

// These are genuinely the stages your backend performs, in order - reading
// files, chunking, embedding, storing. We don't know exactly how long each
// one takes (the backend responds once at the very end, not with live
// progress), so this cycles through them on a timer as a best-effort,
// honest indication of what's actually happening - not fabricated numbers.
const STAGES = ['Reading files', 'Chunking code', 'Generating embeddings', 'Storing in ChromaDB']

export default function Indexing({ repoName, onDone }) {
  const [status, setStatus] = useState('working') // 'working' | 'error'
  const [error, setError] = useState('')
  const [elapsed, setElapsed] = useState(0)
  const [stageIndex, setStageIndex] = useState(0)
  const startedRef = useRef(false)

  useEffect(() => {
    // Guards against React StrictMode / re-renders firing /index twice
    if (startedRef.current) return
    startedRef.current = true

    const elapsedTimer = setInterval(() => setElapsed((e) => e + 0.1), 100)
    const stageTimer = setInterval(() => {
      setStageIndex((i) => Math.min(i + 1, STAGES.length - 1))
    }, 1800)

    indexRepo(repoName)
      .then((data) => {
        clearInterval(elapsedTimer)
        clearInterval(stageTimer)
        onDone({
          files: data.total_files,
          chunks: data.total_chunks,
          vectors: data.vectors_in_db,
          languages: data.languages,
          time: elapsed.toFixed(1),
        })
      })
      .catch((err) => {
        clearInterval(elapsedTimer)
        clearInterval(stageTimer)
        setStatus('error')
        setError(err.response?.data?.detail || 'Indexing failed. Check the backend logs.')
      })

    return () => {
      clearInterval(elapsedTimer)
      clearInterval(stageTimer)
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [repoName])

  if (status === 'error') {
    return (
      <div className="flex h-full w-full flex-col items-center justify-center gap-3 bg-canvas px-6">
        <AlertCircle size={28} className="text-red-500" />
        <p className="text-[14px] font-medium text-ink-900">Indexing failed</p>
        <p className="max-w-sm text-center text-[13px] text-ink-500">{error}</p>
      </div>
    )
  }

  return (
    <div className="flex h-full w-full flex-col items-center justify-center gap-8 overflow-y-auto bg-canvas px-6 py-16">
      <div className="flex h-14 w-14 items-center justify-center rounded-2xl bg-accent-soft">
        <Zap size={22} className="animate-pulse text-accent" />
      </div>

      <div className="text-center">
        <p className="text-[15px] font-medium text-ink-900">Indexing {repoName}</p>
        <p className="mt-1 text-[13px] text-ink-500">This usually takes a few seconds to a minute, depending on repo size.</p>
      </div>

      <div className="w-full max-w-sm space-y-2.5">
        {STAGES.map((stage, i) => (
          <div key={stage} className="flex items-center gap-3 rounded-lg border border-line bg-canvas-surface px-3.5 py-2.5">
            {i < stageIndex ? (
              <Check size={15} className="flex-shrink-0 text-emerald-500" />
            ) : i === stageIndex ? (
              <span className="relative flex h-3.5 w-3.5 flex-shrink-0 items-center justify-center">
                <span className="absolute h-3.5 w-3.5 animate-ping rounded-full bg-accent/40" />
                <span className="h-2 w-2 rounded-full bg-accent" />
              </span>
            ) : (
              <span className="h-3.5 w-3.5 flex-shrink-0 rounded-full border-2 border-line" />
            )}
            <span className={`text-[13px] ${i <= stageIndex ? 'text-ink-900' : 'text-ink-300'}`}>{stage}</span>
          </div>
        ))}
      </div>

      <div className="flex items-center gap-1.5 text-[12px] text-ink-500">
        <Clock size={13} />
        {elapsed.toFixed(1)}s elapsed
      </div>
    </div>
  )
}
