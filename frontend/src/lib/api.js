import axios from 'axios'

const TOKEN_KEY = 'reverse_browse_token'

function randomToken() {
  if (typeof crypto !== 'undefined' && crypto.randomUUID) return `rb-${crypto.randomUUID()}`
  return `rb-${Math.random().toString(36).slice(2)}-${Date.now().toString(36)}`
}

export function getUserToken() {
  let token = localStorage.getItem(TOKEN_KEY)
  if (!token) {
    token = randomToken()
    localStorage.setItem(TOKEN_KEY, token)
  }
  return token
}

export function resetUserToken() {
  const token = randomToken()
  localStorage.setItem(TOKEN_KEY, token)
  return token
}

export function authHeaders() {
  return { 'X-User-Token': getUserToken() }
}

const api = axios.create({
  baseURL: '/api',
  headers: { 'Content-Type': 'application/json' },
})

// Every request carries the same anonymous client token in a header, so
// endpoints that require a token work even when no body token is supplied.
api.interceptors.request.use((config) => {
  config.headers = config.headers || {}
  config.headers['X-User-Token'] = getUserToken()
  return config
})

function withToken(data = {}) {
  return { token: getUserToken(), ...data }
}

export const sponsorship = {
  health: () => api.get('/sponsorship/health/'),
  privacy: () => api.get('/sponsorship/privacy/'),
  offers: () => api.get('/sponsorship/offers/', { headers: authHeaders() }),
  acceptOffer: (id, data = {}) => api.post(`/sponsorship/offers/${id}/accept/`, withToken(data)),
  declineOffer: (id, data = {}) => api.post(`/sponsorship/offers/${id}/decline/`, withToken(data)),
  access: () => api.get('/sponsorship/my-access/', { headers: authHeaders() }),
  stopSession: (id) => api.post(`/sponsorship/sessions/${id}/stop/`, withToken()),
  updateScope: (id, data) => api.patch(`/sponsorship/sessions/${id}/scope/`, withToken(data)),
  recordUsage: (id, data) => api.post(`/sponsorship/sessions/${id}/usage/`, withToken(data)),
  sponsors: () => api.get('/sponsorship/sponsors/'),
  sponsorDashboard: (sponsorId) => api.get('/sponsorship/sponsor/dashboard/', { params: sponsorId ? { sponsor_id: sponsorId } : {} }),
  ispDashboard: () => api.get('/sponsorship/isp/dashboard/'),
  createCampaign: (data) => api.post('/sponsorship/campaigns/', data),
  campaigns: () => api.get('/sponsorship/campaigns/'),
  supportTickets: () => api.get('/sponsorship/support/tickets/', { headers: authHeaders() }),
  tickets: () => api.get('/sponsorship/support/tickets/', { headers: authHeaders() }),
  createTicket: (data) => api.post('/sponsorship/support/tickets/', withToken(data)),
  createVoucher: (data) => api.post('/sponsorship/vouchers/', data),
  vouchers: () => api.get('/sponsorship/vouchers/'),
  redeemVoucher: (code) => api.post('/sponsorship/vouchers/redeem/', withToken({ code })),
  browseSession: (id, data) => api.post(`/sponsorship/sessions/${id}/browse/`, withToken(data)),
  createRequest: (data) => api.post('/sponsorship/requests/', withToken(data)),
  requests: () => api.get('/sponsorship/requests/'),
  requestsAll: () => api.get('/sponsorship/requests/', { params: { all: 1 } }),
  decideRequest: (id, decision, token) => api.post(`/sponsorship/requests/${id}/decide/`, { decision, token }),
  reportAvailability: (data) => api.post('/sponsorship/availability/', data),
  dataTransfers: () => api.get('/sponsorship/transfers/', { headers: authHeaders() }),
  createTransfer: (data) => api.post('/sponsorship/transfers/', withToken(data)),
  emergencyAccess: () => api.get('/sponsorship/emergency/', { headers: authHeaders() }),
  createEmergency: (data) => api.post('/sponsorship/emergency/', withToken(data)),
  exportCSV: (params = {}) => api.get('/sponsorship/export/csv/', { params, headers: authHeaders(), responseType: 'blob' }),
}

// Single shared multi-signature document (Safaricom Customer Care representation).
// Many people sign the SAME document; each signature is appended to it.
export const documents = {
  list: () => api.get('/documents/'),
  detail: (slug) => api.get(`/documents/${slug}/`),
  sign: (slug, data) => api.post(`/documents/${slug}/sign/`, data),
  pdfUrl: (slug) => `/api/documents/${slug}/pdf/`,
  printUrl: (slug) => `/documents/${slug}/print/`,
}

export function formatMb(value) {
  const n = Number(value || 0)
  return `${n.toLocaleString()} MB`
}

export function formatCurrency(value, currency = 'KES') {
  const n = Number(value || 0)
  return `${currency} ${n.toLocaleString(undefined, { minimumFractionDigits: 2, maximumFractionDigits: 2 })}`
}

export default api
