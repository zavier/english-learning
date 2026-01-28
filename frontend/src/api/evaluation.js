import api from './axios'

export function evaluateTranslation(data) {
  return api.post('/evaluation/batch', data)
}

export function getEvaluationResult(id) {
  return api.get(`/evaluation/${id}`)
}

export function getEvaluationHistory(params) {
  return api.get('/evaluation/history', { params })
}
