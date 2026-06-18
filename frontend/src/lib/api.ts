import fetchWithAuth from './http'

export async function apiGet<T = any>(path: string) {
  return (await fetchWithAuth(path, { method: 'GET' })) as T
}

export async function apiPost<T = any>(path: string, body?: any) {
  return (await fetchWithAuth(path, { method: 'POST', body })) as T
}

export async function apiPut<T = any>(path: string, body?: any) {
  return (await fetchWithAuth(path, { method: 'PUT', body })) as T
}

export async function apiPatch<T = any>(path: string, body?: any) {
  return (await fetchWithAuth(path, { method: 'PATCH', body })) as T
}

export async function apiDelete<T = any>(path: string, body?: any) {
  return (await fetchWithAuth(path, { method: 'DELETE', body })) as T
}

const api = {
  get: apiGet,
  post: apiPost,
  put: apiPut,
  patch: apiPatch,
  delete: apiDelete,
}

export default api
