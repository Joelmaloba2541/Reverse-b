const KEY = 'rb_token'

function randomToken() {
  if (window.crypto?.randomUUID) return `rb-${window.crypto.randomUUID()}`
  return `rb-${Math.random().toString(36).slice(2)}-${Date.now().toString(36)}`
}

export function getToken() {
  let token = localStorage.getItem(KEY)
  if (!token) {
    token = randomToken()
    localStorage.setItem(KEY, token)
  }
  return token
}

export function resetToken() {
  const token = randomToken()
  localStorage.setItem(KEY, token)
  return token
}

export function authHeaders() {
  return { 'X-User-Token': getToken() }
}
