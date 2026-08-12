import { useState } from 'react'
import { GitBranch, ChevronRight, AlertCircle } from 'lucide-react'

const RECENT_REPOS = [
  { name: 'Spring Boot App', slug: 'spring-projects/spring-petclinic', lang: 'Java' },
  { name: 'Python API', slug: 'tiangolo/fastapi', lang: 'Python' },
  { name: 'React Dashboard', slug: 'shadcn-ui/ui', lang: 'TypeScript' },
]

const LANG_TINT = {
  Java: 'bg-orange-50 text-orange-600',
  Python: 'bg-sky-50 text-sky-600',
  TypeScript: 'bg-blue-50 text-blue-600',
}

export default function Connect({ onClone, error }) {
  const [url, setUrl] = useState('')
  const [loading, setLoading] = useState(false)

  async function handleSubmit(targetUrl) {
    if (!targetUrl.trim() || loading) return
    setLoading(true)
    try {
      await onClone(targetUrl)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="flex h-full w-full flex-col items-center overflow-y-auto bg-canvas px-6 py-16">
      <p className="text-[15px] text-ink-500">Paste a GitHub URL to start analyzing your codebase.</p>

      <div className="mt-6 w-full max-w-xl">
        <div className="flex items-center gap-2 rounded-lg border border-line bg-canvas-surface px-3.5 py-3 focus-within:border-accent">
          <GitBranch size={16} className="flex-shrink-0 text-ink-300" />
          <input
            value={url}
            onChange={(e) => setUrl(e.target.value)}
            onKeyDown={(e) => e.key === 'Enter' && handleSubmit(url)}
            placeholder="https://github.com/user/project"
            className="w-full bg-transparent font-mono text-[14px] text-ink-900 placeholder:text-ink-300 focus:outline-none"
          />
        </div>

        <button
          onClick={() => handleSubmit(url)}
          disabled={loading}
          className="mt-3 flex w-full items-center justify-center gap-2 rounded-lg bg-accent px-4 py-3 text-[14px] font-medium text-white hover:bg-accent-hover disabled:opacity-60"
        >
          <GitBranch size={15} />
          {loading ? 'Cloning…' : 'Clone repository'}
        </button>

        {error && (
          <div className="mt-3 flex items-center gap-1.5 rounded-md border border-red-200 bg-red-50 px-3 py-2 text-[12px] text-red-600">
            <AlertCircle size={13} className="flex-shrink-0" />
            {error}
          </div>
        )}

        <div className="my-8 flex items-center gap-3">
          <div className="h-px flex-1 bg-line" />
          <span className="text-[12px] text-ink-500">Recent repositories</span>
          <div className="h-px flex-1 bg-line" />
        </div>

        <div className="space-y-2">
          {RECENT_REPOS.map((repo) => (
            <button
              key={repo.slug}
              onClick={() => handleSubmit(`https://github.com/${repo.slug}`)}
              className="flex w-full items-center gap-3 rounded-lg border border-line bg-canvas-surface px-4 py-3 text-left hover:border-line-strong hover:bg-canvas-sunken"
            >
              <div className="flex h-9 w-9 flex-shrink-0 items-center justify-center rounded-lg bg-canvas-sunken">
                <GitBranch size={15} className="text-ink-500" />
              </div>
              <div className="min-w-0 flex-1">
                <p className="text-[13px] font-medium text-ink-900">{repo.name}</p>
                <p className="truncate font-mono text-[12px] text-ink-500">{repo.slug}</p>
              </div>
              <span className={`rounded-md px-2 py-0.5 text-[11px] font-medium ${LANG_TINT[repo.lang]}`}>
                {repo.lang}
              </span>
              <ChevronRight size={15} className="flex-shrink-0 text-ink-300" />
            </button>
          ))}
        </div>
      </div>
    </div>
  )
}
