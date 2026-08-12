import { useState, useEffect } from 'react'
import {
  Code2,
  GitBranch,
  Search,
  Sparkles,
  ShieldCheck,
  Network,
  BookOpen,
  ArrowRight,
  MessageSquare,
  Clock,
} from 'lucide-react'
import { getMyRepos } from '../api.js'

const FEATURES = [
  {
    icon: GitBranch,
    tint: 'text-accent bg-accent-soft',
    title: 'Clone any GitHub repo',
    body: 'Connect any public repository with a single URL. Private repos supported with a token.',
  },
  {
    icon: Search,
    tint: 'text-signal bg-signal-soft',
    title: 'AI code search',
    body: 'Semantic search that understands intent, not just keywords. Find code the way you think about it.',
  },
  {
    icon: Sparkles,
    tint: 'text-amber-600 bg-amber-50',
    title: 'Semantic understanding',
    body: 'Vector embeddings capture meaning, relationships, and patterns across your entire codebase.',
  },
  {
    icon: ShieldCheck,
    tint: 'text-emerald-600 bg-emerald-50',
    title: 'Source citations',
    body: 'Every answer includes exact file and line references. Click a citation to open the code instantly.',
  },
  {
    icon: Network,
    tint: 'text-rose-600 bg-rose-50',
    title: 'Architecture explanation',
    body: 'Auto-generate architectural overviews, dependency graphs, and module relationships.',
  },
  {
    icon: BookOpen,
    tint: 'text-sky-600 bg-sky-50',
    title: 'Deep context',
    body: 'A persistent vector store retains your entire codebase context for accurate, consistent answers.',
  },
]

export default function Landing({ onConnect, onDemo, onContinueRepo }) {
  const [lastRepo, setLastRepo] = useState(null)
  const [loadingLastRepo, setLoadingLastRepo] = useState(true)

  useEffect(() => {
    getMyRepos()
      .then((repos) => setLastRepo(repos.length > 0 ? repos[0] : null))
      .catch(() => setLastRepo(null))
      .finally(() => setLoadingLastRepo(false))
  }, [])

  return (
    <div className="h-full w-full overflow-y-auto bg-canvas">
      <header className="flex items-center justify-between border-b border-line bg-canvas-surface px-8 py-4">
        <div className="flex items-center gap-2">
          <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-accent text-white">
            <Code2 size={16} />
          </div>
          <span className="text-[15px] font-semibold text-ink-900">CodeMind</span>
        </div>
        <nav className="hidden items-center gap-8 text-[13px] text-ink-500 md:flex">
          <a className="hover:text-ink-900" href="#about">About</a>
          <a className="hover:text-ink-900" href="#features">Features</a>
          <a className="flex items-center gap-1.5 hover:text-ink-900" href="#github">
            <GitBranch size={14} /> GitHub
          </a>
        </nav>
        <button
          onClick={onConnect}
          className="rounded-lg bg-accent px-4 py-2 text-[13px] font-medium text-white hover:bg-accent-hover"
        >
          Get started
        </button>
      </header>

      <section className="mx-auto max-w-3xl px-6 pb-20 pt-24 text-center">
        <span className="inline-flex items-center gap-1.5 rounded-full border border-line bg-canvas-surface px-3 py-1 text-[12px] font-medium text-accent shadow-sm">
          <Sparkles size={12} />
          Powered by ChromaDB + code-aware embeddings
        </span>
        <h1 className="mt-6 text-[42px] font-semibold leading-[1.15] tracking-tight text-ink-900 sm:text-[52px]">
          Understand any GitHub
          <br />
          repository <span className="text-accent">with AI</span>
        </h1>
        <p className="mx-auto mt-5 max-w-xl text-[16px] text-ink-500">
          Ask questions in plain English. Get answers with exact file and line
          citations, every time.
        </p>
        <div className="mt-8 flex items-center justify-center gap-3">
          <button
            onClick={onConnect}
            className="flex items-center gap-2 rounded-lg bg-accent px-5 py-2.5 text-[14px] font-medium text-white hover:bg-accent-hover"
          >
            <GitBranch size={15} />
            Connect repository
            <ArrowRight size={15} />
          </button>
          <button
            onClick={onDemo}
            className="flex items-center gap-2 rounded-lg border border-line bg-canvas-surface px-5 py-2.5 text-[14px] font-medium text-ink-700 hover:border-line-strong hover:bg-canvas-sunken"
          >
            <MessageSquare size={15} />
            See demo chat
          </button>
        </div>

        {!loadingLastRepo && lastRepo && (
          <button
            onClick={() => onContinueRepo(lastRepo.repo_url)}
            className="mx-auto mt-4 flex max-w-md items-center gap-3 rounded-lg border border-line bg-canvas-surface px-4 py-3 text-left shadow-sm hover:border-accent hover:shadow-panel"
          >
            <div className="flex h-9 w-9 flex-shrink-0 items-center justify-center rounded-lg bg-accent-soft">
              <Clock size={15} className="text-accent" />
            </div>
            <div className="min-w-0 flex-1">
              <p className="text-[12px] text-ink-500">Continue where you left off</p>
              <p className="truncate font-mono text-[13px] font-medium text-ink-900">{lastRepo.repo_name}</p>
            </div>
            <ArrowRight size={15} className="flex-shrink-0 text-ink-300" />
          </button>
        )}
      </section>

      <section id="features" className="mx-auto max-w-5xl px-6 pb-24">
        <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-3">
          {FEATURES.map((f) => {
            const Icon = f.icon
            return (
              <div
                key={f.title}
                className="rounded-xl border border-line bg-canvas-surface p-5 shadow-sm transition-shadow hover:shadow-panel"
              >
                <div className={`flex h-9 w-9 items-center justify-center rounded-lg ${f.tint}`}>
                  <Icon size={17} />
                </div>
                <p className="mt-4 text-[14px] font-semibold text-ink-900">{f.title}</p>
                <p className="mt-1.5 text-[13px] leading-relaxed text-ink-500">{f.body}</p>
              </div>
            )
          })}
        </div>
      </section>
    </div>
  )
}
