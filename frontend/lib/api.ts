import axios from 'axios'
import { useAuthStore } from '@/lib/store/auth'

const API_BASE_URL = process.env.NEXT_PUBLIC_API_BASE_URL || 'http://localhost:8000/api/v1'

export const apiClient = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
})

// Add request interceptor to include auth token
apiClient.interceptors.request.use((config) => {
  const token = useAuthStore.getState().token
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

// Add response interceptor to handle errors
apiClient.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      useAuthStore.getState().logout()
      window.location.href = '/auth/login'
    }
    return Promise.reject(error)
  }
)

// Auth APIs
export const authApi = {
  verifyOtp: (phone: string, otp: string) =>
    apiClient.post('/auth/verify-otp', { phone, otp }),
  logout: () => apiClient.post('/auth/logout'),
}

// Listing APIs
export const listingApi = {
  createListing: (data: FormData) =>
    apiClient.post('/listings/', data, {
      headers: { 'Content-Type': 'multipart/form-data' },
    }),
  getListings: (params?: Record<string, any>) =>
    apiClient.get('/listings/', { params }),
  getListingById: (id: string) =>
    apiClient.get(`/listings/${id}`),
  updateListing: (id: string, data: any) =>
    apiClient.put(`/listings/${id}`, data),
  deleteListing: (id: string) =>
    apiClient.delete(`/listings/${id}`),
}

// Market Price APIs
export const priceApi = {
  getPrices: (params?: Record<string, any>) =>
    apiClient.get('/prices/', { params }),
  getLatestPrices: () =>
    apiClient.get('/prices/latest'),
  getTrends: (params?: Record<string, any>) =>
    apiClient.get('/prices/trends', { params }),
}

// Prediction APIs
export const predictionApi = {
  getPrediction: (data: any) =>
    apiClient.post('/predict/', data),
  getPredictions: (params?: Record<string, any>) =>
    apiClient.get('/predict/', { params }),
}

// Chat APIs
export const chatApi = {
  sendMessage: (data: any) =>
    apiClient.post('/chat/messages', data),
  getMessages: (params?: Record<string, any>) =>
    apiClient.get('/chat/messages', { params }),
  getConversations: (params?: Record<string, any>) =>
    apiClient.get('/chat/conversations', { params }),
  grokChat: (data: any) =>
    apiClient.post('/chat/grok', data),
}

// Order APIs
export const orderApi = {
  createOrder: (data: any) =>
    apiClient.post('/orders/', data),
  getOrders: (params?: Record<string, any>) =>
    apiClient.get('/orders/', { params }),
  getOrderById: (id: string) =>
    apiClient.get(`/orders/${id}`),
  updateOrderStatus: (id: string, data: any) =>
    apiClient.patch(`/orders/${id}/status`, data),
  createPaymentIntent: (orderId: string) =>
    apiClient.post(`/orders/${orderId}/payment-intent`, {}),
}

export default apiClient
