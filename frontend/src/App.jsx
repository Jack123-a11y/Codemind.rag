import { useState, useEffect, lazy, Suspense } from 'react'
import { Code2, LayoutDashboard, MessageSquare, Settings as SettingsIcon, GitBranch, RotateCcw, LogOut, Loader2 } from 'lucide-react'
import { cloneRepo, repoNameFromLocation, getRepoStatus, getMe, logout as apiLogout, setUnauthorizedHandler } from './api.js'

const Login = lazy(() => import('./pages/Login.jsx'))
const Landing = lazy(() => import('./pages/Landing.jsx'))
const Connect = lazy(() => import('./pages/Connect.jsx'))
const Indexing = lazy(() => import('./pages/Indexing.jsx'))
const Dashboard = lazy(() => import('./pages/Dashboard.jsx'))
const Chat = lazy(() => import('./pages/Chat.jsx'))
const Settings = lazy(() => import('./pages/Settings.jsx'))

const NAV_ITEMS = [
  { id: 'dashboard', label: 'Dashboard', icon: LayoutDashboard },
  { id: 'chat', label: 'Chat', icon: MessageSquare },
  { id: 'settings', label: 'Settings', icon: SettingsIcon },
]

const SESSION_KEY = 'codemind_session'
const RESTORABLE_SCREENS = ['dashboard', 'chat', 'settings']

const WELCOME_MESSAGE = {
  id: 0,
  role: 'assistant',
  text: "Ask me anything about the indexed repository — architecture, specific functions, where something is implemented, or how a flow works.",
}

function loadSession() {
  try {
    const raw = localStorage.getItem(SESSION_KEY)
    if (!raw) return null
    const parsed = JSON.parse(raw)
    if (RESTORABLE_SCREENS.includes(parsed.screen) && parsed.repoName) {
      return parsed
    }
    return null
  } catch {
    return null
  }
}

function PageFallback() {
  return (
    <div className="flex h-full w-full items-center justify-center text-ink-300">
      <Loader2 size={20} className="animate-spin" />
    </div>
  )
}

export default function App() {
  const initialSession = loadSession()

  // undefined = "still checking", null = "not logged in", object = "logged in"
  // This three-state distinction matters: without it, a page refresh
  // would flash the Login screen for a split second even for an already
  // logged-in user, every single time, while the real check is pending.
  const [user, setUser] = useState(undefined)
  const [screen, setScreen] = useState(initialSession?.screen || 'landing')
  const [repoName, setRepoName] = useState(initialSession?.repoName || '')
  const [indexStats, setIndexStats] = useState(initialSession?.indexStats || null)
  const [cloneError, setCloneError] = useState('')
  const [pendingQuestion, setPendingQuestion] = useState('')
  const [chatMessages, setChatMessages] = useState([WELCOME_MESSAGE])

  // On load, ask the backend "is my stored token still good" instead of
  // just trusting that a token sitting in localStorage is valid - it
  // could be expired or the account could have been deleted server-side.
  useEffect(() => {
    getMe()
      .then((me) => setUser(me))
      .catch(() => setUser(null))
  }, [])

  // Registered once, used everywhere: if ANY API call anywhere in the
  // app gets a 401 back (token expired mid-session, not just at login),
  // this fires and logs the user out for real, instead of the app
  // silently failing every subsequent request.
  useEffect(() => {
    setUnauthorizedHandler(() => {
      setUser(null)
      setScreen('landing')
    })
  }, [])

  useEffect(() => {
    window.history.replaceState({ screen }, '')
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [])

  useEffect(() => {
    function handlePopState(event) {
      setScreen(event.state?.screen || 'landing')
    }
    window.addEventListener('popstate', handlePopState)
    return () => window.removeEventListener('popstate', handlePopState)
  }, [])

  function navigate(nextScreen) {
    if (nextScreen === screen) return
    window.history.pushState({ screen: nextScreen }, '')
    setScreen(nextScreen)
  }

  useEffect(() => {
    if (RESTORABLE_SCREENS.includes(screen) && repoName) {
      localStorage.setItem(SESSION_KEY, JSON.stringify({ screen, repoName, indexStats }))
    }
  }, [screen, repoName, indexStats])

  function handleAuthenticated(userInfo) {
    // The JWT itself was already stored by signup()/login() in api.js -
    // this just updates React state so the UI reacts to it.
    setUser(userInfo)
    navigate('landing')
  }

  function handleLogout() {
    apiLogout()
    localStorage.removeItem(SESSION_KEY)
    setUser(null)
    setRepoName('')
    setIndexStats(null)
    setChatMessages([WELCOME_MESSAGE])
    navigate('landing')
  }

  async function handleClone(url) {
    setCloneError('')
    try {
      const data = await cloneRepo(url)
      const name = repoNameFromLocation(data.location)
      setRepoName(name)

      // If this repo was already indexed before (by this user, on any
      // previous day/session), skip straight to Dashboard instead of
      // re-running the full embedding pipeline for data that hasn't
      // changed. Only genuinely new repos go through Indexing.
      const status = await getRepoStatus(name)
      if (status.indexed) {
        setIndexStats({
          files: status.total_files,
          chunks: status.total_chunks,
          vectors: status.vectors_in_db,
          languages: status.languages,
        })
        navigate('dashboard')
      } else {
        navigate('indexing')
      }
    } catch (err) {
      setCloneError(
        err.response?.data?.detail || 'Could not clone that repository. Check the URL and try again.',
      )
    }
  }

  function handleIndexDone(stats) {
    setIndexStats(stats)
    navigate('dashboard')
  }

  function handleNewRepo() {
    localStorage.removeItem(SESSION_KEY)
    setRepoName('')
    setIndexStats(null)
    setPendingQuestion('')
    setChatMessages([WELCOME_MESSAGE])
    navigate('connect')
  }

  // Still checking whether a stored token is valid - render nothing
  // meaningful yet rather than guessing.
  if (user === undefined) {
    return (
      <div className="flex h-screen w-full items-center justify-center bg-canvas text-ink-300">
        <Loader2 size={20} className="animate-spin" />
      </div>
    )
  }

  if (!user) {
    return (
      <div className="flex h-screen w-full flex-col bg-canvas">
        <Suspense fallback={<PageFallback />}>
          <Login onAuthenticated={handleAuthenticated} />
        </Suspense>
      </div>
    )
  }

  const isAppShell = ['dashboard', 'chat', 'settings'].includes(screen)

  return (
    <div className="flex h-screen w-full flex-col bg-canvas">
      {isAppShell && (
        <header className="flex flex-shrink-0 items-center justify-between border-b border-line bg-canvas-surface px-5 py-2.5">
          <div className="flex items-center gap-2">
            <div className="flex h-7 w-7 items-center justify-center rounded-lg bg-accent text-white">
              <Code2 size={14} />
            </div>
            <span className="text-[14px] font-semibold text-ink-900">CodeMind</span>
            <span className="text-ink-300">/</span>
            <span className="flex items-center gap-1.5 font-mono text-[13px] text-ink-500">
              <GitBranch size={12} />
              {repoName}
            </span>
          </div>

          <div className="flex items-center gap-2">
            <nav className="flex items-center gap-1 rounded-lg border border-line bg-canvas p-1">
              {NAV_ITEMS.map((item) => {
                const Icon = item.icon
                const active = screen === item.id
                return (
                  <button
                    key={item.id}
                    onClick={() => navigate(item.id)}
                    className={`flex items-center gap-1.5 rounded-md px-3 py-1.5 text-[12.5px] font-medium transition-colors ${
                      active ? 'bg-accent-soft text-accent' : 'text-ink-500 hover:text-ink-900'
                    }`}
                  >
                    <Icon size={13} />
                    {item.label}
                  </button>
                )
              })}
            </nav>
            <button
              onClick={handleNewRepo}
              className="flex items-center gap-1.5 rounded-lg border border-line px-3 py-1.5 text-[12.5px] font-medium text-ink-500 hover:border-line-strong hover:bg-canvas-sunken"
            >
              <RotateCcw size={13} />
              New repo
            </button>
            <button
              onClick={handleLogout}
              aria-label="Log out"
              className="flex items-center gap-1.5 rounded-lg border border-line px-2.5 py-1.5 text-[12.5px] font-medium text-ink-500 hover:border-line-strong hover:bg-canvas-sunken"
            >
              <LogOut size={13} />
            </button>
          </div>
        </header>
      )}

      <div className="min-h-0 flex-1">
        <Suspense fallback={<PageFallback />}>
          {screen === 'landing' && (
            <Landing
              onConnect={() => navigate('connect')}
              onDemo={() => navigate('chat')}
              onContinueRepo={handleClone}
            />
          )}
          {screen === 'connect' && <Connect onClone={handleClone} error={cloneError} />}
          {screen === 'indexing' && <Indexing repoName={repoName} onDone={handleIndexDone} />}
          {screen === 'dashboard' && (
            <Dashboard
              stats={indexStats}
              onAsk={(q) => {
                setPendingQuestion(q)
                navigate('chat')
              }}
            />
          )}
          {screen === 'chat' && (
            <Chat
              repoName={repoName}
              initialQuestion={pendingQuestion}
              messages={chatMessages}
              setMessages={setChatMessages}
            />
          )}
          {screen === 'settings' && (
            <Settings repoName={repoName} onRepoDeleted={handleNewRepo} chatMessages={chatMessages} />
          )}
        </Suspense>
      </div>
    </div>
  )
}
