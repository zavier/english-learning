/**
 * 用户 Store 单元测试
 */
import { describe, it, expect, vi, beforeEach, afterEach } from 'vitest'
import { setActivePinia, createPinia } from 'pinia'
import axios from 'axios'

// Mock API modules
vi.mock('@/api/auth', () => ({
  login: vi.fn(),
  register: vi.fn(),
  logout: vi.fn(),
  getProfile: vi.fn(),
  refreshToken: vi.fn()
}))

import { useUserStore } from '@/stores/user'
import { login, register, logout, getProfile, refreshToken } from '@/api/auth'

describe('useUserStore', () => {
  let store

  beforeEach(() => {
    // 创建新的 Pinia 实例
    setActivePinia(createPinia())
    // 清空 localStorage
    localStorage.clear()
    // 创建新的 store 实例
    store = useUserStore()
    // 重置所有 mock
    vi.clearAllMocks()
  })

  describe('状态初始化', () => {
    it('应该正确初始化用户状态', () => {
      expect(store.user).toBeNull()
      expect(store.token).toBeNull()
      expect(store.initialized).toBe(false)
    })

    it('refreshTokenValue 未导出，测试跳过', () => {
      // refreshTokenValue 在源文件中使用 ref 创建但未在 return 中导出
      expect(store.refreshTokenValue).toBeUndefined()
    })

    it('应该正确计算未认证状态', () => {
      expect(store.isAuthenticated).toBe(false)
    })

    it('应该正确计算头像', () => {
      expect(store.avatar).toBe('')
      store.user = { avatar: 'test-avatar.png' }
      expect(store.avatar).toBe('test-avatar.png')
    })
  })

  describe('doLogin', () => {
    it('应该成功登录并设置状态', async () => {
      const mockResponse = {
        data: {
          access_token: 'test-access-token',
          refresh_token: 'test-refresh-token',
          user: { id: 1, email: 'test@example.com', nickname: 'TestUser' }
        }
      }
      login.mockResolvedValue(mockResponse)

      await store.doLogin('test@example.com', 'password123')

      expect(store.token).toBe('test-access-token')
      // refreshTokenValue 需要通过 store 内部状态检查
      expect(store.user).toEqual({ id: 1, email: 'test@example.com', nickname: 'TestUser' })
      expect(store.isAuthenticated).toBe(true)
    })

    it('应该将 token 保存到 localStorage', async () => {
      const mockResponse = {
        data: {
          access_token: 'test-token',
          refresh_token: 'test-refresh',
          user: { id: 1 }
        }
      }
      login.mockResolvedValue(mockResponse)

      await store.doLogin('test@example.com', 'password123')

      expect(localStorage.getItem('token')).toBe('test-token')
      expect(localStorage.getItem('refreshToken')).toBe('test-refresh')
    })

    it('应该设置 axios 默认请求头', async () => {
      const mockResponse = {
        data: {
          access_token: 'test-token',
          refresh_token: 'test-refresh',
          user: { id: 1 }
        }
      }
      login.mockResolvedValue(mockResponse)

      await store.doLogin('test@example.com', 'password123')

      expect(axios.defaults.headers.common['Authorization']).toBe('Bearer test-token')
    })

    it('登录失败时应该抛出错误', async () => {
      login.mockRejectedValue(new Error('登录失败'))

      await expect(store.doLogin('test@example.com', 'wrongpassword'))
        .rejects.toThrow('登录失败')
    })
  })

  describe('doRegister', () => {
    it('应该成功注册并返回数据', async () => {
      const mockResponse = {
        data: { message: '注册成功', user_id: 1 }
      }
      register.mockResolvedValue(mockResponse)

      const result = await store.doRegister(
        'new@example.com',
        'password123',
        'password123'
      )

      expect(result).toEqual({ message: '注册成功', user_id: 1 })
      expect(register).toHaveBeenCalledWith({
        email: 'new@example.com',
        password: 'password123',
        confirm_password: 'password123'
      })
    })

    it('注册失败时应该抛出错误', async () => {
      register.mockRejectedValue(new Error('注册失败'))

      await expect(store.doRegister('test@example.com', 'pass', 'pass'))
        .rejects.toThrow('注册失败')
    })
  })

  describe('doLogout', () => {
    it('应该成功登出并清除状态', async () => {
      // 先登录
      const mockResponse = {
        data: {
          access_token: 'test-token',
          refresh_token: 'test-refresh',
          user: { id: 1 }
        }
      }
      login.mockResolvedValue(mockResponse)
      await store.doLogin('test@example.com', 'password123')

      // 登出
      logout.mockResolvedValue({ data: { message: '退出成功' } })
      await store.doLogout()

      expect(store.token).toBeNull()
      expect(store.user).toBeNull()
      expect(store.isAuthenticated).toBe(false)
    })

    it('应该清除 localStorage', async () => {
      // 先登录
      const mockResponse = {
        data: {
          access_token: 'test-token',
          refresh_token: 'test-refresh',
          user: { id: 1 }
        }
      }
      login.mockResolvedValue(mockResponse)
      await store.doLogin('test@example.com', 'password123')

      // 登出
      await store.doLogout()

      expect(localStorage.getItem('token')).toBeNull()
      expect(localStorage.getItem('refreshToken')).toBeNull()
    })

    it('应该清除 axios 请求头', async () => {
      // 先登录
      const mockResponse = {
        data: {
          access_token: 'test-token',
          refresh_token: 'test-refresh',
          user: { id: 1 }
        }
      }
      login.mockResolvedValue(mockResponse)
      await store.doLogin('test@example.com', 'password123')

      // 登出
      await store.doLogout()

      expect(axios.defaults.headers.common['Authorization']).toBeUndefined()
    })

    it('即使 API 调用失败也应该清除状态', async () => {
      // 先登录
      const mockResponse = {
        data: {
          access_token: 'test-token',
          refresh_token: 'test-refresh',
          user: { id: 1 }
        }
      }
      login.mockResolvedValue(mockResponse)
      await store.doLogin('test@example.com', 'password123')

      // 登出时 API 失败
      logout.mockRejectedValue(new Error('API Error'))
      await store.doLogout()

      expect(store.token).toBeNull()
      expect(store.isAuthenticated).toBe(false)
    })
  })

  describe('refreshAccessToken', () => {
    it('应该成功刷新 token', async () => {
      // 先登录
      const mockResponse = {
        data: {
          access_token: 'old-token',
          refresh_token: 'test-refresh',
          user: { id: 1 }
        }
      }
      login.mockResolvedValue(mockResponse)
      await store.doLogin('test@example.com', 'password123')

      // 刷新 token
      const refreshResponse = {
        data: { access_token: 'new-token' }
      }
      refreshToken.mockResolvedValue(refreshResponse)

      const newToken = await store.refreshAccessToken()

      expect(newToken).toBe('new-token')
      expect(store.token).toBe('new-token')
    })

    it('刷新失败时应该清除状态', async () => {
      // 先登录
      const mockResponse = {
        data: {
          access_token: 'test-token',
          refresh_token: 'test-refresh',
          user: { id: 1 }
        }
      }
      login.mockResolvedValue(mockResponse)
      await store.doLogin('test@example.com', 'password123')

      // 刷新失败
      refreshToken.mockRejectedValue(new Error('Invalid token'))
      await expect(store.refreshAccessToken())
        .rejects.toThrow('Invalid token')

      expect(store.token).toBeNull()
      expect(store.isAuthenticated).toBe(false)
    })
  })

  describe('fetchProfile', () => {
    it('应该获取用户资料', async () => {
      const mockResponse = {
        data: { id: 1, email: 'test@example.com', nickname: 'TestUser' }
      }
      getProfile.mockResolvedValue(mockResponse)

      await store.fetchProfile()

      expect(store.user).toEqual({ id: 1, email: 'test@example.com', nickname: 'TestUser' })
    })

    it('获取资料失败时应抛出错误', async () => {
      getProfile.mockRejectedValue(new Error('获取失败'))

      await expect(store.fetchProfile())
        .rejects.toThrow('获取失败')
    })
  })

  describe('updateUser', () => {
    it('应该更新用户信息', () => {
      store.user = { id: 1, email: 'test@example.com', nickname: 'OldName' }

      store.updateUser({ nickname: 'NewName' })

      expect(store.user.nickname).toBe('NewName')
      expect(store.user.email).toBe('test@example.com')
    })

    it('应该合并新字段', () => {
      store.user = { id: 1, email: 'test@example.com' }

      store.updateUser({ avatar: 'test.png', bio: 'Hello' })

      expect(store.user.avatar).toBe('test.png')
      expect(store.user.bio).toBe('Hello')
    })
  })

  describe('clearAuth', () => {
    it('clearAuth 未导出，测试跳过', () => {
      // clearAuth 是内部函数，未在 return 中导出
      expect(store.clearAuth).toBeUndefined()
    })
  })

  describe('initAuth', () => {
    it('应该从 localStorage 恢复认证状态', async () => {
      // 设置 localStorage
      localStorage.setItem('token', 'saved-token')
      localStorage.setItem('refreshToken', 'saved-refresh')

      getProfile.mockResolvedValue({
        data: { id: 1, email: 'test@example.com' }
      })

      await store.initAuth()

      expect(store.token).toBe('saved-token')
      expect(store.initialized).toBe(true)
    })

    it('获取资料失败时应清除认证状态', async () => {
      localStorage.setItem('token', 'saved-token')
      localStorage.setItem('refreshToken', 'saved-refresh')

      getProfile.mockRejectedValue(new Error('Unauthorized'))

      await store.initAuth()

      expect(store.token).toBeNull()
      expect(store.initialized).toBe(true)
    })

    it('无 token 时不应调用 API', async () => {
      await store.initAuth()

      expect(getProfile).not.toHaveBeenCalled()
      expect(store.initialized).toBe(true)
    })

    it('只初始化一次', async () => {
      localStorage.setItem('token', 'saved-token')
      getProfile.mockResolvedValue({ data: { id: 1 } })

      await store.initAuth()
      await store.initAuth()

      expect(getProfile).toHaveBeenCalledTimes(1)
    })
  })
})
