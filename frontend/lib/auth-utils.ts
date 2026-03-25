import { redirect } from 'next/navigation'
import { useAuthStore } from '@/lib/store/auth'

export function withAuth(Component: any) {
  return function ProtectedComponent(props: any) {
    const { isAuthenticated, token } = useAuthStore()

    if (!isAuthenticated || !token) {
      redirect('/auth/login')
    }

    return <Component {...props} />
  }
}

export async function checkAuth() {
  const { isAuthenticated } = useAuthStore()
  return isAuthenticated
}
