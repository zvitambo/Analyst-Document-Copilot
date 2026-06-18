import React, { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import supabase from '@/lib/supabase'

export default function SignUp() {
  const [email, setEmail] = useState('')
  const [status, setStatus] = useState<string | null>(null)
  const navigate = useNavigate()

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault()
    setStatus('Creating account...')
    try {
      const { error } = await supabase.auth.signUp({ email })
      if (error) throw error
      setStatus('Sign-up complete. Check your email for confirmation.')
    } catch (err: any) {
      setStatus(err.message || 'Sign-up failed')
    }
  }

  return (
    <main className="p-8">
      <h1 className="text-2xl mb-4">Sign up</h1>
      <form onSubmit={handleSubmit} className="space-y-3 max-w-md">
        <label className="block">
          <span className="text-sm">Email</span>
          <input
            type="email"
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            required
            className="mt-1 block w-full rounded border px-3 py-2"
          />
        </label>
        <div>
          <button className="px-4 py-2 bg-indigo-600 text-white rounded">Create account</button>
        </div>
      </form>
      {status && <p className="mt-4">{status}</p>}
      <p className="mt-6">
        <button onClick={() => navigate('/signin')} className="text-indigo-600">Back to sign in</button>
      </p>
    </main>
  )
}
