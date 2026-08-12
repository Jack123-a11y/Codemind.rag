import { useState, useRef, useEffect } from 'react'
import ReactMarkdown from 'react-markdown'
import { PrismLight as SyntaxHighlighter } from 'react-syntax-highlighter'
import python from 'react-syntax-highlighter/dist/esm/languages/prism/python'
import javascript from 'react-syntax-highlighter/dist/esm/languages/prism/javascript'
import typescript from 'react-syntax-highlighter/dist/esm/languages/prism/typescript'
import java from 'react-syntax-highlighter/dist/esm/languages/prism/java'
import css from 'react-syntax-highlighter/dist/esm/languages/prism/css'
import json from 'react-syntax-highlighter/dist/esm/languages/prism/json'
import markdown from 'react-syntax-highlighter/dist/esm/languages/prism/markdown'
import { oneLight, oneDark } from 'react-syntax-highlighter/dist/esm/styles/prism'

SyntaxHighlighter.registerLanguage('python', python)
SyntaxHighlighter.registerLanguage('javascript', javascript)
SyntaxHighlighter.registerLanguage('typescript', typescript)
SyntaxHighlighter.registerLanguage('java', java)
SyntaxHighlighter.registerLanguage('css', css)
SyntaxHighlighter.registerLanguage('json', json)
SyntaxHighlighter.registerLanguage('markdown', markdown)

// Matches the languages actually registered above - anything the backend
// sends outside this set (e.g. "cpp", "c", "unknown") falls back to plain
// text rendering below instead of crashing on an unregistered language.
const SUPPORTED_LANGUAGES = new Set([
  'python', 'javascript', 'typescript', 'java', 'css', 'json', 'markdown',
])
import {
  FileCode2,
  Send,
  Sparkles,
  X,
  ExternalLink,
  ChevronRight,
  Loader2,
  Info,
  Network,
  Wrench,
  Search,
  PanelLeft,
} from 'lucide-react'
import { askRepository, getRepoFiles } from '../api.js'
import ArchitecturePanel from '../components/ArchitecturePanel.jsx'
import ToolsPanel from '../components/ToolsPanel.jsx'

function CitationChip({ source, onOpen }) {
  return (
    <button
      onClick={() => onOpen(source)}
      className="inline-flex items-center gap-1.5 rounded-md border border-line bg-canvas-sunken px-2.5 py-1 font-mono text-[12px] text-ink-700 hover:border-signal hover:text-signal transition-colors"
    >
      <FileCode2 size={13} className="text-signal" />
      {source.file}:{source.start_line}-{source.end_line}
      <ChevronRight size={12} className="text-ink-300" />
    </button>
  )
}

function ChatMessage({ message, onOpenCitation }) {
  const isUser = message.role === 'user'
  return (
    <div className={`flex ${isUser ? 'justify-end' : 'justify-start'}`}>
      <div
        className={
          isUser
            ? 'max-w-[75%] rounded-2xl rounded-tr-sm bg-ink-900 px-4 py-2.5 text-[14px] leading-relaxed text-white'
            : 'max-w-[80%] rounded-2xl rounded-tl-sm border border-line bg-canvas-surface px-4 py-3 text-[14px] leading-relaxed text-ink-900 shadow-sm'
        }
      >
        {isUser ? (
          <p className="whitespace-pre-wrap break-words">{message.text}</p>
        ) : message.loading ? (
          <span className="flex items-center gap-2 text-ink-500">
            <Loader2 size={14} className="animate-spin" />
            Searching the codebase…
          </span>
        ) : message.error ? (
          <p className="text-red-600">{message.text}</p>
        ) : (
          <>
            <div className="prose-sm">
              <ReactMarkdown
                components={{
                  code({ inline, className, children, ...props }) {
                    const match = /language-(\w+)/.exec(className || '')
                    if (inline) {
                      return (
                        <code className="rounded bg-canvas-sunken px-1.5 py-0.5 font-mono text-[13px] text-accent">
                          {children}
                        </code>
                      )
                    }
                    return (
                      <div className="my-2 overflow-hidden rounded-lg border border-line">
                        <SyntaxHighlighter
                          language={match ? match[1] : 'python'}
                          style={oneLight}
                          customStyle={{
                            margin: 0,
                            fontSize: '12.5px',
                            padding: '12px 14px',
                            background: '#F8F9FB',
                          }}
                          {...props}
                        >
                          {String(children).replace(/\n$/, '')}
                        </SyntaxHighlighter>
                      </div>
                    )
                  },
                  p({ children }) {
                    return <p className="mb-2 last:mb-0">{children}</p>
                  },
                }}
              >
                {message.text}
              </ReactMarkdown>
            </div>
            {message.sources && message.sources.length > 0 && (
              <div className="mt-2 flex flex-wrap gap-1.5">
                {message.sources.map((s, i) => (
                  <CitationChip key={`${s.file}-${s.start_line}-${i}`} source={s} onOpen={onOpenCitation} />
                ))}
              </div>
            )}
          </>
        )}
      </div>
    </div>
  )
}

// Deliberately dark - reads as "you're now looking at raw source," a visual
// break from the light chat/citation chrome around it, similar to how an
// editor's file-preview pane looks different from its surrounding UI.
function CodePanel({ source, onClose }) {
  if (!source) return null
  return (
    <aside className="flex w-[360px] flex-shrink-0 flex-col border-l border-line bg-ink-900">
      <div className="flex items-center justify-between border-b border-white/10 px-4 py-3">
        <div className="flex items-center gap-2 overflow-hidden">
          <FileCode2 size={15} className="flex-shrink-0 text-signal" />
          <span className="truncate font-mono text-[13px] text-white">{source.file}</span>
        </div>
        <button
          onClick={onClose}
          aria-label="Close code panel"
          className="rounded-md p-1 text-white/50 hover:bg-white/10 hover:text-white"
        >
          <X size={16} />
        </button>
      </div>

      <div className="flex-1 overflow-auto p-3">
        {source.content ? (
          SUPPORTED_LANGUAGES.has(source.language) ? (
            <SyntaxHighlighter
              language={source.language}
              style={oneDark}
              showLineNumbers
              startingLineNumber={source.start_line}
              customStyle={{
                margin: 0,
                fontSize: '12.5px',
                borderRadius: '8px',
                background: '#161821',
              }}
            >
              {source.content}
            </SyntaxHighlighter>
          ) : (
            <pre className="overflow-auto rounded-lg bg-[#161821] p-3 font-mono text-[12.5px] leading-relaxed text-white/90">
              {source.content}
            </pre>
          )
        ) : (
          <div className="flex items-start gap-2 rounded-lg border border-white/10 bg-white/5 p-3 text-[12px] text-white/60">
            <Info size={14} className="mt-0.5 flex-shrink-0" />
            Lines {source.start_line}-{source.end_line}. Add the chunk text to each
            source in <code className="font-mono text-white/80">/ask</code>'s response to preview code here.
          </div>
        )}
      </div>

      <div className="border-t border-white/10 px-4 py-3">
        <button className="flex w-full items-center justify-center gap-2 rounded-md border border-white/15 px-3 py-2 font-mono text-[12px] text-white/80 hover:bg-white/10">
          <ExternalLink size={13} />
          Open in repository
        </button>
      </div>
    </aside>
  )
}

const WELCOME_MESSAGE = {
  id: 0,
  role: 'assistant',
  text: "Ask me anything about the indexed repository — architecture, specific functions, where something is implemented, or how a flow works.",
}

function FileSidebar({ repoName, onAskAboutFile }) {
  const [files, setFiles] = useState([])
  const [search, setSearch] = useState('')
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    getRepoFiles(repoName)
      .then((data) => setFiles(data))
      .catch(() => setFiles([]))
      .finally(() => setLoading(false))
  }, [repoName])

  const filtered = files.filter((f) => f.file.toLowerCase().includes(search.toLowerCase()))

  return (
    <aside className="flex w-[220px] flex-shrink-0 flex-col border-r border-line bg-canvas-surface">
      <div className="border-b border-line p-3">
        <div className="flex items-center gap-2 rounded-md border border-line bg-canvas px-2.5 py-1.5">
          <Search size={13} className="text-ink-300" />
          <input
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            placeholder="Filter files"
            className="w-full bg-transparent font-mono text-[12px] text-ink-900 placeholder:text-ink-300 focus:outline-none"
          />
        </div>
      </div>
      <div className="flex-1 overflow-y-auto p-2">
        {loading ? (
          <div className="flex items-center justify-center py-6 text-ink-300">
            <Loader2 size={16} className="animate-spin" />
          </div>
        ) : filtered.length === 0 ? (
          <p className="px-2 py-4 text-center text-[12px] text-ink-500">
            {files.length === 0 ? 'No indexed files found.' : 'No files match.'}
          </p>
        ) : (
          filtered.map((f) => (
            <button
              key={f.file}
              onClick={() => onAskAboutFile(f.file)}
              className="flex w-full items-center gap-2 rounded-md px-2 py-1.5 text-left hover:bg-canvas-sunken"
              title={f.file}
            >
              <FileCode2 size={13} className="flex-shrink-0 text-ink-300" />
              <span className="truncate font-mono text-[12px] text-ink-700">{f.file}</span>
            </button>
          ))
        )}
      </div>
    </aside>
  )
}

export default function Chat({ repoName, initialQuestion, messages, setMessages }) {
  const [input, setInput] = useState('')
  const [activeCitation, setActiveCitation] = useState(null)
  const [sending, setSending] = useState(false)
  const [showArchitecture, setShowArchitecture] = useState(false)
  const [showTools, setShowTools] = useState(false)
  const [showFiles, setShowFiles] = useState(false)
  const scrollRef = useRef(null)
  const askedInitial = useRef(false)

  useEffect(() => {
    scrollRef.current?.scrollTo({ top: scrollRef.current.scrollHeight, behavior: 'smooth' })
  }, [messages])

  useEffect(() => {
    if (initialQuestion && !askedInitial.current) {
      askedInitial.current = true
      sendMessage(initialQuestion)
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [initialQuestion])

  async function sendMessage(question) {
    const trimmed = question.trim()
    if (!trimmed || sending) return

    const userMsg = { id: `u-${Date.now()}`, role: 'user', text: trimmed }
    const loadingId = `a-${Date.now()}`
    const loadingMsg = { id: loadingId, role: 'assistant', loading: true }

    setMessages((m) => [...m, userMsg, loadingMsg])
    setInput('')
    setSending(true)

    try {
      const data = await askRepository(trimmed, repoName)
      setMessages((m) =>
        m.map((msg) =>
          msg.id === loadingId
            ? { id: msg.id, role: 'assistant', text: data.answer, sources: data.sources || [] }
            : msg,
        ),
      )
    } catch (err) {
      setMessages((m) =>
        m.map((msg) =>
          msg.id === loadingId
            ? {
                id: msg.id,
                role: 'assistant',
                error: true,
                text:
                  err.response?.data?.detail ||
                  'Could not reach the backend. Is it running on localhost:8000?',
              }
            : msg,
        ),
      )
    } finally {
      setSending(false)
    }
  }

  return (
    <div className="flex h-full w-full bg-canvas text-ink-900">
      {showFiles && (
        <FileSidebar
          repoName={repoName}
          onAskAboutFile={(file) => {
            sendMessage(`Explain what ${file} does`)
          }}
        />
      )}

      <div className="flex min-w-0 flex-1 flex-col">
        <header className="flex items-center justify-between border-b border-line bg-canvas-surface px-6 py-3.5">
          <div className="flex items-center gap-2">
            <button
              onClick={() => setShowFiles((v) => !v)}
              disabled={!repoName}
              aria-label="Toggle file browser"
              className={`rounded-md p-1.5 hover:bg-canvas-sunken disabled:opacity-50 ${
                showFiles ? 'text-accent' : 'text-ink-500'
              }`}
            >
              <PanelLeft size={16} />
            </button>
            <div>
              <p className="text-[14px] font-semibold text-ink-900">Repo Copilot</p>
              <p className="text-[12px] text-ink-500">Ask anything about this codebase</p>
            </div>
          </div>
          <div className="flex items-center gap-2">
            <button
              onClick={() => setShowTools(true)}
              disabled={!repoName}
              className="flex items-center gap-1.5 rounded-lg border border-line px-3 py-1.5 text-[12.5px] font-medium text-ink-700 hover:border-line-strong hover:bg-canvas-sunken disabled:opacity-50"
            >
              <Wrench size={14} />
              Tools
            </button>
            <button
              onClick={() => setShowArchitecture(true)}
              disabled={!repoName}
              className="flex items-center gap-1.5 rounded-lg border border-line px-3 py-1.5 text-[12.5px] font-medium text-ink-700 hover:border-line-strong hover:bg-canvas-sunken disabled:opacity-50"
            >
              <Network size={14} />
              View architecture
            </button>
          </div>
        </header>

        <main ref={scrollRef} className="flex-1 space-y-4 overflow-y-auto px-6 py-6">
          {messages.map((m) => (
            <ChatMessage key={m.id} message={m} onOpenCitation={setActiveCitation} />
          ))}
        </main>

        <div className="border-t border-line bg-canvas-surface px-6 py-4">
          <div className="flex items-center gap-2 rounded-xl border border-line bg-canvas px-3 py-2 focus-within:border-accent">
            <Sparkles size={15} className="flex-shrink-0 text-accent" />
            <input
              value={input}
              onChange={(e) => setInput(e.target.value)}
              onKeyDown={(e) => e.key === 'Enter' && sendMessage(input)}
              placeholder="Ask about this codebase…"
              className="w-full bg-transparent text-[14px] text-ink-900 placeholder:text-ink-300 focus:outline-none"
            />
            <button
              onClick={() => sendMessage(input)}
              disabled={sending}
              aria-label="Send message"
              className="flex h-8 w-8 flex-shrink-0 items-center justify-center rounded-lg bg-accent text-white hover:bg-accent-hover disabled:opacity-60"
            >
              {sending ? <Loader2 size={14} className="animate-spin" /> : <Send size={14} />}
            </button>
          </div>
        </div>
      </div>

      {activeCitation && <CodePanel source={activeCitation} onClose={() => setActiveCitation(null)} />}

      {showArchitecture && (
        <ArchitecturePanel
          repoName={repoName}
          onClose={() => setShowArchitecture(false)}
        />
      )}

      {showTools && (
        <ToolsPanel
          repoName={repoName}
          onClose={() => setShowTools(false)}
        />
      )}
    </div>
  )
}
