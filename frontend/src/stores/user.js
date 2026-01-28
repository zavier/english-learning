import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { login, register, logout, getProfile, refreshToken } from '@/api/auth'
import axios from 'axios'

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || '/api'

export const useUserStore = defineStore('user', () => {
  const user = ref(null)
  const token = ref(localStorage.getItem('token') || null)
  const refreshTokenValue = ref(localStorage.getItem('refreshToken') || null)
  const initialized = ref(false)

  const isAuthenticated = computed(() => !!token.value && !!user.value)
  const avatar = computed(() => user.value?.avatar || '')

  async function initAuth() {
    if (initialized.value) return

    const savedToken = localStorage.getItem('token')
    if (savedToken) {
      token.value = savedToken
      refreshTokenValue.value = localStorage.getItem('refreshToken')

      try {
        await fetchProfile()
      } catch (error) {
        console.error('Failed to fetch profile:', error)
        clearAuth()
      }
    }
    initialized.value = true
  }

  async function fetchProfile() {
    const response = await getProfile()
    user.value = response.data
  }

  async function doLogin(email, password) {
    const response = await login({ email, password })
    const { access_token, refresh_token, user: userData } = response.data

    token.value = access_token
    refreshTokenValue.value = refresh_token
    user.value = userData

    localStorage.setItem('token', access_token)
    localStorage.setItem('refreshToken', refresh_token)

    axios.defaults.headers.common['Authorization'] = `Bearer ${access_token}`
  }

  async function doRegister(email, password, confirmPassword) {
    const response = await register({ email, password, confirm_password: confirmPassword })
    return response.data
  }

  async function doLogout() {
    try {
      await logout()
    } catch (error) {
      console.error('Logout error:', error)
    } finally {
      clearAuth()
    }
  }

  function clearAuth() {
    token.value = null
    refreshTokenValue.value = null
    user.value = null
    localStorage.removeItem('token')
    localStorage.removeItem('refreshToken')
    delete axios.defaults.headers.common['Authorization']
  }

  async function refreshAccessToken() {
    try {
      const response = await refreshToken({ refresh_token: refreshTokenValue.value })
      const { access_token } = response.data

      token.value = access_token
      localStorage.setItem('token', access_token)
      axios.defaults.headers.common['Authorization'] = `Bearer ${access_token}`

      return access_token
    } catch (error) {
      console.error('Failed to refresh token:', error)
      clearAuth()
      throw error
    }
  }

  function updateUser(userData) {
    user.value = { ...user.value, ...userData }
  }

  return {
    user,
    token,
    isAuthenticated,
    avatar,
    initialized,
    initAuth,
    fetchProfile,
    doLogin,
    doRegister,
    doLogout,
    refreshAccessToken,
    updateUser
  }
})
