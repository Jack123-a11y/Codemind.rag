import axios from 'axios'

const TOKEN_KEY = 'codemind_token'

const api = axios.create({
  baseURL: 'http://localhost:8000',
  headers: { 'Content-Type': 'application/json' },
})

// Every request automatically gets the stored token attached, if one
// exists - so individual API functions never have to remember to pass
// it themselves.
api.interceptors.request.use((config) => {
  const token = localStorage.getItem(TOKEN_KEY)
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

// If ANY request comes back 401 (token missing, expired, or invalid),
// something outside this file needs to know - it can't clear React
// state itself. onUnauthorized is registered by App.jsx on startup, so
// a session expiring mid-use anywhere in the app triggers a real logout
// instead of the app quietly failing on every subsequent request.
let onUnauthorized = () => {}
export function setUnauthorizedHandler(handler) {
  onUnauthorized = handler
}

api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem(TOKEN_KEY)
      onUnauthorized()
    }
    return Promise.reject(error)
  },
)

export async function signup(email, password) {
  const res = await api.post('/auth/signup', { email, password })
  localStorage.setItem(TOKEN_KEY, res.data.access_token)
  return res.data.user
}

export async function login(email, password) {
  const res = await api.post('/auth/login', { email, password })
  localStorage.setItem(TOKEN_KEY, res.data.access_token)
  return res.data.user
}

export async function getMe() {
  const res = await api.get('/auth/me')
  return res.data
}

export function logout() {
  localStorage.removeItem(TOKEN_KEY)
}

export async function getRepoFiles(repoName) {
  const res = await api.get(`/repos/${repoName}/files`)
  return res.data.files // [{ file, language }]
}

export async function getRepoStatus(repoName) {
  const res = await api.get(`/repos/${repoName}/status`)
  return res.data // { indexed, total_files?, total_chunks?, vectors_in_db?, languages? }
}

export async function getMyRepos() {
  const res = await api.get('/my-repos')
  return res.data.repos // [{ repo_name, repo_url, last_accessed }]
}

export async function cloneRepo(repoUrl) {
  const res = await api.post('/clone', { repo_url: repoUrl })
  return res.data // { message, location }
}

export function repoNameFromLocation(location) {
  // location comes straight from the backend (e.g. "data/repos/alice__app",
  // or "data\\repos\\alice__app" on Windows) - deriving the name from
  // this, rather than re-guessing it from the original URL, means the
  // frontend can never disagree with whatever naming scheme the backend
  // actually used.
  const normalized = location.replace(/\\/g, '/')
  return normalized.split('/').filter(Boolean).pop()
}

export async function indexRepo(repoName) {
  const res = await api.post('/index', { repo_name: repoName })
  return res.data // { message, repository, total_chunks, vectors_in_db }
}

export async function askRepository(question, repoName) {
  const res = await api.post('/ask', { question, repo_name: repoName })
  return res.data // { question, answer, sources }
}

export async function getArchitectureDiagram(repoName) {
  const res = await api.get(`/architecture/${repoName}/diagram`)
  return res.data // { repository, mermaid }
}

export async function generateDocs(repoName, file) {
  const res = await api.post('/generate-docs', { repo_name: repoName, file })
  return res.data // { repository, file, documentation }
}

export async function generateTests(repoName, file) {
  const res = await api.post('/generate-tests', { repo_name: repoName, file })
  return res.data // { repository, file, used_style_reference, tests }
}

export async function explainBug(repoName, errorMessage) {
  const res = await api.post('/explain-bug', { repo_name: repoName, error_message: errorMessage })
  return res.data // { error_message, diagnosis, sources }
}

export async function reindexRepo(repoName) {
  const res = await api.post('/reindex', { repo_name: repoName })
  return res.data // { message, files_changed, files_updated_or_added, files_deleted }
}

export async function deleteRepo(repoName) {
  const res = await api.delete(`/repos/${repoName}`)
  return res.data // { message, repository }
}

export default api
