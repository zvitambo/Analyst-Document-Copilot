import { createClient, SupabaseClient } from '@supabase/supabase-js'
import env from './env'

// Browser Supabase client used throughout the SPA.
export const supabase: SupabaseClient = createClient(env.SUPABASE_URL, env.SUPABASE_ANON_KEY)

export async function getSession() {
  return await supabase.auth.getSession()
}

export function onAuthStateChange(cb: (event: string, session: any) => void) {
  // supabase.auth.onAuthStateChange returns { data: { subscription } }
  const { data } = supabase.auth.onAuthStateChange((event, session) => cb(event, session))
  return data.subscription
}

export default supabase
