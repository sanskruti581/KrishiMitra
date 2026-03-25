import { create } from 'zustand'
import { persist } from 'zustand/middleware'

export type UserRole = 'farmer' | 'buyer' | 'admin'

interface AuthState {
  token: string | null
  phone: string | null
  role: UserRole | null
  isAuthenticated: boolean
  setToken: (token: string) => void
  setPhone: (phone: string) => void
  setRole: (role: UserRole) => void
  logout: () => void
}

export const useAuthStore = create<AuthState>()(
  persist(
    (set) => ({
      token: null,
      phone: null,
      role: null,
      isAuthenticated: false,
      setToken: (token) =>
        set(() => ({
          token,
          isAuthenticated: true,
        })),
      setPhone: (phone) => set(() => ({ phone })),
      setRole: (role) => set(() => ({ role })),
      logout: () =>
        set(() => ({
          token: null,
          phone: null,
          role: null,
          isAuthenticated: false,
        })),
    }),
    {
      name: 'auth-storage',
    }
  )
)
