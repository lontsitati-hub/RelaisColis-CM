import { defineStore } from 'pinia'
import { ref } from 'vue'
import api from '@/services/api'

export interface User {
  id: number
  username: string
  email: string
  first_name: string
  last_name: string
  role: 'ADMIN' | 'MANAGER' | 'RELAY_MANAGER' | 'CLIENT' | 'COURIER'
  role_label: string
}

export const useAuthStore = defineStore('auth', () => {
  const user = ref<User | null>(null)
  const loading = ref(false)
  const initialized = ref(false)

  const isAuthenticated = () => !!user.value

  async function login(username: string, password: string) {
    loading.value = true

    try {
      const response = await api.post('/auth/token/', {
        username,
        password,
      })

      localStorage.setItem('access_token', response.data.access)
      localStorage.setItem('refresh_token', response.data.refresh)

      await fetchUser()
    } finally {
      loading.value = false
    }
  }

  async function fetchUser() {
    const response = await api.get('/auth/me/')
    user.value = response.data.data
    initialized.value = true
  }

  async function initialize() {
    if (initialized.value) return

    const token = localStorage.getItem('access_token')

    if (!token) {
      initialized.value = true
      return
    }

    try {
      await fetchUser()
    } catch {
      logout()
    }

    initialized.value = true
  }

  function logout() {
    localStorage.removeItem('access_token')
    localStorage.removeItem('refresh_token')
    user.value = null
    initialized.value = true
  }

  return {
    user,
    loading,
    initialized,
    isAuthenticated,
    login,
    logout,
    fetchUser,
    initialize,
  }
})
