import env from './env'
import supabase from './supabase'

type HttpMethod = 'GET' | 'POST' | 'PUT' | 'PATCH' | 'DELETE'

export type HttpOptions = {
  method?: HttpMethod
  headers?: HeadersInit
  body?: any
  signal?: AbortSignal
}

async function getAccessToken(): Promise<string | null> {
  try {
    const resp = await supabase.auth.getSession()
    // supabase-js v2 returns { data: { session } }
    const data: any = resp?.data ?? resp
    const session = data?.session
    return session?.access_token ?? null
  } catch (err) {
    return null
  }
}

export async function fetchWithAuth(path: string, opts: HttpOptions = {}) {
  const method = opts.method ?? 'GET'
  const url = path.startsWith('http') ? path : `${env.API_BASE_URL}${path}`

  const headers: Record<string, string> = {
    ...(opts.headers as Record<string, string> || {}),
  }

  let body: BodyInit | undefined
  if (opts.body !== undefined && opts.body !== null) {
    if (opts.body instanceof FormData) {
      body = opts.body
      // browser will set correct Content-Type for FormData
    } else {
      headers['Content-Type'] = 'application/json'
      body = JSON.stringify(opts.body)
    }
  }

  const token = await getAccessToken()
  if (token) {
    headers['Authorization'] = `Bearer ${token}`
  }

  const res = await fetch(url, {
    method,
    headers,
    body,
    signal: opts.signal,
  })

  const contentType = res.headers.get('content-type') || ''
  const isJson = contentType.includes('application/json')

  if (res.ok) {
    if (isJson) return await res.json()
    return await res.text()
  }

  // Attempt to parse error body for a useful message
  let errBody: any = null
  try {
    errBody = isJson ? await res.json() : await res.text()
  } catch (_) {
    errBody = null
  }

  const message = errBody?.message || errBody || res.statusText || `HTTP ${res.status}`
  const err: any = new Error(String(message))
  err.status = res.status
  err.body = errBody
  throw err
}

export default fetchWithAuth
