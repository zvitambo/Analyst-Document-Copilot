import React, { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import supabase from '@/lib/supabase'
import Button from '@/components/ui/button'
import Input from '@/components/ui/input'
import Label from '@/components/ui/label'
import Card from '@/components/ui/card'

export default function SignUp() {
  const [email, setEmail] = useState('')
  const [status, setStatus] = useState<string | null>(null)
  const navigate = useNavigate()

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault()
    setStatus('Creating account...')
    try {
      const { error } = await supabase.auth.signInWithOtp({
        email,
        options: {
          emailRedirectTo: `${window.location.origin}/auth/callback`,
        },
      })

      if (error) throw error
      setStatus('Sign-up complete. Check your email for confirmation.')
    } catch (err: any) {
      setStatus(err.message || 'Sign-up failed')
    }
  }

  return (
    <main className="flex min-h-[60vh] items-start justify-center py-12 px-4">
      <Card>
        <h1 className="text-3xl font-medium mb-2 text-center">Create account</h1>
        <p className="text-sm text-center text-gray-400 mb-6">Register with your email address</p>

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

          <div className="flex items-center justify-center">
            <Button type="submit">Create account</Button>
          </div>
        </form>

        {status && <p className="mt-4 text-center text-sm text-gray-300">{status}</p>}

        <div className="mt-4 text-center">
          <button onClick={() => navigate('/signin')} className="text-sm text-indigo-600">Back to sign in</button>
        </div>
      </Card>
    </main>
  )
}
