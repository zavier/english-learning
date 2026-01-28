import api from './axios'

export function generateQuestions(params) {
  return api.get('/questions/generate', { params })
}

export function getLevelTest() {
  return api.get('/questions/level-test')
}

export function getTopics() {
  return api.get('/questions/topics')
}

export function getQuestionHistory(params) {
  return api.get('/questions/history', { params })
}

export function submitAnswer(data) {
  return api.post('/questions/submit', data)
}
