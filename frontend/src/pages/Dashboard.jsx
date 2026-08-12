import { FileText, Layers, Database, Clock, BarChart3, Zap, ArrowRight } from 'lucide-react'

const SUGGESTED = [
  'Explain the project architecture',
  'Find all API endpoints',
  'How does authentication work?',
  'What database models exist?',
  'Generate a project summary',
]

const LANGUAGE_COLORS = [
  'bg-sky-500', 'bg-accent', 'bg-amber-500', 'bg-emerald-500',
  'bg-rose-500', 'bg-violet-500', 'bg-teal-500',
]

export default function Dashboard({ stats, onAsk }) {
  const files = stats?.files ?? '—'
  const chunks = stats?.chunks ?? '—'
  const vectors = stats?.vectors ?? '—'
  const time = stats?.time ? `${stats.time}s` : '—'
  const languages = stats?.languages || []

  return (
    <div className="h-full w-full overflow-y-auto bg-canvas px-6 py-8">
      <div className="mx-auto max-w-5xl">
        <div className="grid grid-cols-2 gap-4 sm:grid-cols-4">
          <div className="rounded-xl border border-line bg-canvas-surface p-4 shadow-sm">
            <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-sky-50 text-sky-600">
              <FileText size={15} />
            </div>
            <p className="mt-3 text-[22px] font-semibold text-ink-900">{files}</p>
            <p className="text-[12px] text-ink-500">Files</p>
          </div>
          <div className="rounded-xl border border-line bg-canvas-surface p-4 shadow-sm">
            <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-accent-soft text-accent">
              <Layers size={15} />
            </div>
            <p className="mt-3 text-[22px] font-semibold text-ink-900">{chunks}</p>
            <p className="text-[12px] text-ink-500">Chunks</p>
          </div>
          <div className="rounded-xl border border-line bg-canvas-surface p-4 shadow-sm">
            <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-emerald-50 text-emerald-600">
              <Database size={15} />
            </div>
            <p className="mt-3 text-[22px] font-semibold text-ink-900">{vectors}</p>
            <p className="text-[12px] text-ink-500">Vectors</p>
          </div>
          <div className="rounded-xl border border-line bg-canvas-surface p-4 shadow-sm">
            <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-amber-50 text-amber-600">
              <Clock size={15} />
            </div>
            <p className="mt-3 text-[22px] font-semibold text-ink-900">{time}</p>
            <p className="text-[12px] text-ink-500">Index time</p>
          </div>
        </div>

        <div className="mt-4 grid grid-cols-1 gap-4 lg:grid-cols-2">
          <div className="rounded-xl border border-line bg-canvas-surface p-5 shadow-sm">
            <div className="mb-4 flex items-center gap-2">
              <BarChart3 size={15} className="text-accent" />
              <p className="text-[14px] font-semibold text-ink-900">Languages</p>
            </div>
            {languages.length > 0 ? (
              <div className="space-y-4">
                {languages.map((l, i) => (
                  <div key={l.language}>
                    <div className="mb-1.5 flex items-center justify-between text-[13px]">
                      <span className="capitalize text-ink-700">{l.language}</span>
                      <span className="font-mono text-ink-500">{l.percentage}%</span>
                    </div>
                    <div className="h-1.5 w-full overflow-hidden rounded-full bg-canvas-sunken">
                      <div
                        className={`h-full rounded-full ${LANGUAGE_COLORS[i % LANGUAGE_COLORS.length]}`}
                        style={{ width: `${l.percentage}%` }}
                      />
                    </div>
                  </div>
                ))}
              </div>
            ) : (
              <p className="text-[13px] text-ink-500">
                Index a repository to see its language breakdown here.
              </p>
            )}
          </div>

          <div className="rounded-xl border border-line bg-canvas-surface p-5 shadow-sm">
            <div className="mb-4 flex items-center gap-2">
              <Zap size={15} className="text-accent" />
              <p className="text-[14px] font-semibold text-ink-900">Suggested questions</p>
            </div>
            <div className="space-y-2">
              {SUGGESTED.map((q) => (
                <button
                  key={q}
                  onClick={() => onAsk(q)}
                  className="flex w-full items-center justify-between rounded-lg border border-line bg-canvas px-3.5 py-2.5 text-left text-[13px] text-ink-700 hover:border-accent hover:text-accent"
                >
                  {q}
                  <ArrowRight size={14} className="flex-shrink-0 text-ink-300" />
                </button>
              ))}
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}
