export const apiBase = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000'

export async function api(path, options = {}) {
  const res = await fetch(`${apiBase}${path}`, options)
  if (!res.ok) {
    let detail = 'Request failed'
    try { detail = (await res.json()).detail || detail } catch {}
    throw new Error(detail)
  }
  if (res.status === 204) return null
  return res.json()
}
