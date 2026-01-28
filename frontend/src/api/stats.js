import api from './axios'

export function getSummary() {
  return api.get('/stats/summary')
}

export function getHistory(params) {
  return api.get('/stats/history', { params })
}

export function getWeaknesses() {
  return api.get('/stats/weaknesses')
}

export function getProgressData(params) {
  return api.get('/stats/progress', { params })
}

export function getAccuracyByTopic() {
  return api.get('/stats/accuracy-by-topic')
}
