const API_URL = import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000'

export async function api(path, { token, ...options } = {}) {
  const headers = { 'Content-Type': 'application/json', ...(options.headers || {}) }
  if (token) headers.Authorization = `Bearer ${token}`
  const response = await fetch(`${API_URL}${path}`, { ...options, headers })
  if (response.status === 204) return null
  const data = await response.json().catch(() => ({}))
  if (!response.ok) {
    const message = Array.isArray(data.detail)
      ? data.detail.map(item => item.msg).join(', ')
      : (data.detail || 'Something went wrong')
    const error = new Error(message)
    error.status = response.status
    throw error
  }
  return data
}
