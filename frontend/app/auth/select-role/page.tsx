'use client'

import { useState, useEffect } from 'react'
import { useRouter } from 'next/navigation'
import { Button } from '@/components/ui/button'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { RadioGroup, RadioGroupItem } from '@/components/ui/radio-group'
import { Label } from '@/components/ui/label'
import { useAuthStore } from '@/lib/store/auth'
import { Leaf } from 'lucide-react'

export default function SelectRolePage() {
  const [selectedRole, setSelectedRole] = useState('')
  const [loading, setLoading] = useState(false)
  const router = useRouter()
  const { phone, setRole } = useAuthStore()

  useEffect(() => {
    if (!phone) {
      router.push('/auth/login')
    }
  }, [phone, router])

  const handleRoleSelection = async (e: React.FormEvent) => {
    e.preventDefault()
    setLoading(true)
    try {
      setRole(selectedRole as 'farmer' | 'buyer' | 'admin')
      router.push(`/dashboard/${selectedRole}`)
    } catch (error) {
      console.error('Error selecting role:', error)
      alert('Failed to select role. Please try again.')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-green-50 to-yellow-50 flex items-center justify-center p-4">
      <Card className="w-full max-w-md">
        <CardHeader className="space-y-2">
          <div className="flex items-center justify-center gap-2 mb-4">
            <Leaf className="w-8 h-8 text-green-600" />
            <span className="text-2xl font-bold text-green-700">KrushiMitra</span>
          </div>
          <CardTitle className="text-center">Select Your Role</CardTitle>
          <CardDescription className="text-center">
            Choose how you want to use KrushiMitra
          </CardDescription>
        </CardHeader>
        <CardContent>
          <form onSubmit={handleRoleSelection} className="space-y-6">
            <RadioGroup value={selectedRole} onValueChange={setSelectedRole}>
              <div className="space-y-4">
                {/* Farmer */}
                <div className="flex items-center space-x-2 p-4 border-2 rounded-lg cursor-pointer hover:bg-green-50 transition-colors"
                  onClick={() => setSelectedRole('farmer')}>
                  <RadioGroupItem value="farmer" id="farmer" />
                  <Label htmlFor="farmer" className="cursor-pointer flex-1">
                    <div className="font-semibold text-green-700">Farmer</div>
                    <div className="text-sm text-muted-foreground">Sell your crops & get AI insights</div>
                  </Label>
                </div>

                {/* Buyer */}
                <div className="flex items-center space-x-2 p-4 border-2 rounded-lg cursor-pointer hover:bg-blue-50 transition-colors"
                  onClick={() => setSelectedRole('buyer')}>
                  <RadioGroupItem value="buyer" id="buyer" />
                  <Label htmlFor="buyer" className="cursor-pointer flex-1">
                    <div className="font-semibold text-blue-700">Buyer</div>
                    <div className="text-sm text-muted-foreground">Browse & purchase fresh crops</div>
                  </Label>
                </div>

                {/* Admin */}
                <div className="flex items-center space-x-2 p-4 border-2 rounded-lg cursor-pointer hover:bg-purple-50 transition-colors"
                  onClick={() => setSelectedRole('admin')}>
                  <RadioGroupItem value="admin" id="admin" />
                  <Label htmlFor="admin" className="cursor-pointer flex-1">
                    <div className="font-semibold text-purple-700">Admin</div>
                    <div className="text-sm text-muted-foreground">Manage platform & analytics</div>
                  </Label>
                </div>
              </div>
            </RadioGroup>

            <Button type="submit" className="w-full" disabled={loading || !selectedRole}>
              {loading ? 'Loading Dashboard...' : 'Continue'}
            </Button>
          </form>
        </CardContent>
      </Card>
    </div>
  )
}
