'use client'

import { useState, useEffect } from 'react'
import { useRouter } from 'next/navigation'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { useAuthStore } from '@/lib/store/auth'
import { Leaf, ArrowLeft } from 'lucide-react'

export default function VerifyOtpPage() {
  const [otp, setOtp] = useState('')
  const [loading, setLoading] = useState(false)
  const [timer, setTimer] = useState(60)
  const router = useRouter()
  const { phone, setToken } = useAuthStore()

  useEffect(() => {
    if (!phone) {
      router.push('/auth/login')
      return
    }

    const interval = setInterval(() => {
      setTimer((prev) => (prev > 0 ? prev - 1 : 0))
    }, 1000)

    return () => clearInterval(interval)
  }, [phone, router])

  const handleOtpSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!otp.match(/^\d{6}$/)) {
      alert('Please enter a valid 6-digit OTP')
      return
    }

    setLoading(true)
    try {
      // TODO: Integrate with FastAPI backend
      // const response = await axios.post('/auth/verify-otp', { phone, otp })
      // setToken(response.data.token)
      
      // Mock implementation
      setToken('mock-jwt-token')
      router.push('/dashboard')
    } catch (error) {
      console.error('Error verifying OTP:', error)
      alert('Invalid OTP. Please try again.')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-green-50 to-yellow-50 flex items-center justify-center p-4">
      <Card className="w-full max-w-md">
        <CardHeader className="space-y-2">
          <div className="flex items-center justify-between mb-4">
            <Button
              variant="ghost"
              size="icon"
              onClick={() => router.push('/auth/login')}
            >
              <ArrowLeft className="w-4 h-4" />
            </Button>
            <div className="flex items-center justify-center gap-2 flex-1">
              <Leaf className="w-6 h-6 text-green-600" />
              <span className="text-lg font-bold text-green-700">KrushiMitra</span>
            </div>
          </div>
          <CardTitle className="text-center">Verify OTP</CardTitle>
          <CardDescription className="text-center">
            Enter the 6-digit code sent to +91{phone}
          </CardDescription>
        </CardHeader>
        <CardContent>
          <form onSubmit={handleOtpSubmit} className="space-y-4">
            <div className="space-y-2">
              <Label htmlFor="otp">OTP</Label>
              <Input
                id="otp"
                type="text"
                placeholder="000000"
                value={otp}
                onChange={(e) => setOtp(e.target.value.replace(/\D/g, '').slice(0, 6))}
                maxLength={6}
                className="text-center text-2xl tracking-widest"
                disabled={loading}
              />
            </div>
            <Button type="submit" className="w-full" disabled={loading || otp.length !== 6}>
              {loading ? 'Verifying...' : 'Verify OTP'}
            </Button>
            <div className="text-center text-sm text-muted-foreground">
              {timer > 0 ? (
                <>Resend in {timer}s</>
              ) : (
                <Button variant="link" className="p-0 h-auto" onClick={() => setTimer(60)}>
                  Resend OTP
                </Button>
              )}
            </div>
          </form>
        </CardContent>
      </Card>
    </div>
  )
}
