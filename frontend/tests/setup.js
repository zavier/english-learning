/**
 * 前端测试配置
 * Vitest + Vue Test Utils + Pinia 测试设置
 */
import { vi } from 'vitest'
import { createPinia, setActivePinia } from 'pinia'

// Mock localStorage
const localStorageMock = {
  store: {},
  getItem(key) {
    return this.store[key] || null
  },
  setItem(key, value) {
    this.store[key] = String(value)
  },
  removeItem(key) {
    delete this.store[key]
  },
  clear() {
    this.store = {}
  }
}

// 设置 localStorage mock
Object.defineProperty(global, 'localStorage', {
  value: localStorageMock,
  writable: true
})

// Mock window.location
Object.defineProperty(global, 'location', {
  value: {
    href: '',
    pathname: '/',
    origin: 'http://localhost:3000'
  },
  writable: true
})

// Mock matchMedia
Object.defineProperty(global, 'matchMedia', {
  value: vi.fn().mockImplementation(query => ({
    matches: false,
    media: query,
    onchange: null,
    addListener: vi.fn(),
    removeListener: vi.fn(),
    addEventListener: vi.fn(),
    removeEventListener: vi.fn(),
    dispatchEvent: vi.fn(),
  })),
  writable: true
})

// Setup testing pinia for all tests
export function setupPinia() {
  const pinia = createPinia()
  setActivePinia(pinia)
  return pinia
}

// Global test timeout
vi.setConfig({
  testTimeout: 10000,
})

// Console mock for cleaner test output
vi.spyOn(console, 'error').mockImplementation(() => {})
vi.spyOn(console, 'warn').mockImplementation(() => {})
