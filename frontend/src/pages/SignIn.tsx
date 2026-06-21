import React, { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import supabase from '@/lib/supabase'
import Button from '@/components/ui/button'
import Input from '@/components/ui/input'
import Label from '@/components/ui/label'
import Card from '@/components/ui/card'

export default function SignIn() {
  const [email, setEmail] = useState('')
  const [status, setStatus] = useState<string | null>(null)
  const navigate = useNavigate()

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault()
    setStatus('Sending sign-in link...')
    try {
      const { error } = await supabase.auth.signInWithOtp({ email })
      if (error) throw error
      setStatus('Magic link sent — check your inbox.')
    } catch (err: any) {
      setStatus(err.message || 'Sign-in failed')
    }
  }

  return (
    <main className="flex min-h-[60vh] items-start justify-center py-12 px-4">
      <Card>
        <h1 className="text-3xl font-medium mb-2 text-center">Sign in</h1>
        <p className="text-sm text-center text-gray-400 mb-6">Sign in with a magic link via email</p>

        <form onSubmit={handleSubmit} className="space-y-4">
          <div>
            <Label>Email</Label>
            <Input
              type="email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              required
              placeholder="you@example.com"
            />
          </div>

          <div className="flex items-center justify-center gap-3">
            <Button type="submit">Send magic link</Button>
            <button type="button" onClick={() => navigate('/signup')} className="text-sm text-indigo-600">Create account</button>
          </div>
        </form>

        {status && <p className="mt-4 text-center text-sm text-gray-300">{status}</p>}
      </Card>
    </main>
  )
}
