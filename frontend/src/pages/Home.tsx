import React, { useEffect, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import supabase from '@/lib/supabase'

export default function Home() {
  const [email, setEmail] = useState<string | null>(null)
  const navigate = useNavigate()

  useEffect(() => {
    let mounted = true
    ;(async () => {
      const { data } = await supabase.auth.getSession()
      const session = (data as any)?.session
      if (!session && mounted) {
        navigate('/signin')
        return
      }
      if (mounted) setEmail(session?.user?.email ?? null)
    })()
    return () => { mounted = false }
  }, [navigate])

  async function handleSignOut() {
    await supabase.auth.signOut()
    navigate('/signin')
  }

  return (
    <main className="p-8">
      <h1 className="text-2xl mb-4">Welcome</h1>
      <p className="mb-4">Signed in as: {email ?? '—'}</p>
      <button onClick={handleSignOut} className="px-4 py-2 bg-gray-200 rounded">Sign out</button>
    </main>
  )
}
