// Frontend environment validation and exports.
type Env = {
  API_BASE_URL: string
  SUPABASE_URL: string
  SUPABASE_ANON_KEY: string
}

function required(name: string, value: unknown): string {
  if (typeof value !== 'string' || value.trim() === '') {
    throw new Error(`Missing required env var: VITE_${name}`)
  }
  return value
}

const API_BASE_URL = required('API_BASE_URL', import.meta.env.VITE_API_BASE_URL)
const SUPABASE_URL = required('SUPABASE_URL', import.meta.env.VITE_SUPABASE_URL)
const SUPABASE_ANON_KEY = required('SUPABASE_ANON_KEY', import.meta.env.VITE_SUPABASE_ANON_KEY)

export const env: Env = {
  API_BASE_URL: API_BASE_URL.replace(/\/+$/, ''),
  SUPABASE_URL: SUPABASE_URL.replace(/\/+$/, ''),
  SUPABASE_ANON_KEY,
}

export default env
