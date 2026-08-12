import { useState } from 'react'
import { Code2, Mail, Lock, ArrowRight, Loader2, AlertCircle } from 'lucide-react'
import { signup, login } from '../api.js'

export default function Login({ onAuthenticated }) {
  const [mode, setMode] = useState('login') // 'login' | 'signup'
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [confirmPassword, setConfirmPassword] = useState('')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  async function handleSubmit(e) {
    e.preventDefault()
    setError('')

    if (mode === 'signup' && password !== confirmPassword) {
      setError('Passwords don\'t match.')
      return
    }
    if (password.length < 8) {
      setError('Password must be at least 8 characters.')
      return
    }

    setLoading(true)
    try {
      const user = mode === 'signup' ? await signup(email, password) : await login(email, password)
      onAuthenticated(user)
    } catch (err) {
      // The backend intentionally returns the same message for "wrong
      // password" and "no such account" (see auth_routes.py) - this just
      // displays whatever it sent, rather than guessing at a friendlier
      // message that might leak which case actually happened.
      setError(err.response?.data?.detail || 'Something went wrong. Is the backend running?')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="flex h-full w-full items-center justify-center bg-canvas px-6">
      <div className="w-full max-w-sm">
        <div className="mb-8 flex flex-col items-center">
          <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-accent text-white">
            <Code2 size={20} />
          </div>
          <p className="mt-3 text-[18px] font-semibold text-ink-900">
            {mode === 'login' ? 'Welcome back' : 'Create your account'}
          </p>
          <p className="mt-1 text-[13px] text-ink-500">
            {mode === 'login' ? 'Sign in to CodeMind' : 'Start indexing your repositories'}
          </p>
        </div>

        <form onSubmit={handleSubmit} className="space-y-3">
          <div>
            <label className="mb-1.5 block text-[11px] font-medium uppercase tracking-wide text-ink-500">
              Email
            </label>
            <div className="flex items-center gap-2 rounded-lg border border-line bg-canvas-surface px-3 py-2.5 focus-within:border-accent">
              <Mail size={15} className="flex-shrink-0 text-ink-300" />
              <input
                type="email"
                required
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                placeholder="you@example.com"
                className="w-full bg-transparent text-[14px] text-ink-900 placeholder:text-ink-300 focus:outline-none"
              />
            </div>
          </div>

          <div>
            <label className="mb-1.5 block text-[11px] font-medium uppercase tracking-wide text-ink-500">
              Password
            </label>
            <div className="flex items-center gap-2 rounded-lg border border-line bg-canvas-surface px-3 py-2.5 focus-within:border-accent">
              <Lock size={15} className="flex-shrink-0 text-ink-300" />
              <input
                type="password"
                required
                minLength={8}
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                placeholder="At least 8 characters"
                className="w-full bg-transparent text-[14px] text-ink-900 placeholder:text-ink-300 focus:outline-none"
              />
            </div>
          </div>

          {mode === 'signup' && (
            <div>
              <label className="mb-1.5 block text-[11px] font-medium uppercase tracking-wide text-ink-500">
                Confirm password
              </label>
              <div className="flex items-center gap-2 rounded-lg border border-line bg-canvas-surface px-3 py-2.5 focus-within:border-accent">
                <Lock size={15} className="flex-shrink-0 text-ink-300" />
                <input
                  type="password"
                  required
                  minLength={8}
                  value={confirmPassword}
                  onChange={(e) => setConfirmPassword(e.target.value)}
                  placeholder="Re-enter your password"
                  className="w-full bg-transparent text-[14px] text-ink-900 placeholder:text-ink-300 focus:outline-none"
                />
              </div>
            </div>
          )}

          {error && (
            <div className="flex items-center gap-1.5 rounded-md border border-red-200 bg-red-50 px-3 py-2 text-[12.5px] text-red-600">
              <AlertCircle size={13} className="flex-shrink-0" />
              {error}
            </div>
          )}

          <button
            type="submit"
            disabled={loading}
            className="flex w-full items-center justify-center gap-2 rounded-lg bg-accent px-4 py-2.5 text-[14px] font-medium text-white hover:bg-accent-hover disabled:opacity-60"
          >
            {loading ? (
              <Loader2 size={15} className="animate-spin" />
            ) : (
              <>
                {mode === 'login' ? 'Sign in' : 'Create account'}
                <ArrowRight size={15} />
              </>
            )}
          </button>
        </form>

        <p className="mt-5 text-center text-[13px] text-ink-500">
          {mode === 'login' ? "Don't have an account? " : 'Already have an account? '}
          <button
            onClick={() => {
              setMode(mode === 'login' ? 'signup' : 'login')
              setError('')
            }}
            className="font-medium text-accent hover:underline"
          >
            {mode === 'login' ? 'Sign up' : 'Sign in'}
          </button>
        </p>
      </div>
    </div>
  )
}
