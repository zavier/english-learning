import { defineStore } from 'pinia'
import { ref, computed } from 'vue'

export const usePracticeStore = defineStore('practice', () => {
  const currentQuestions = ref([])
  const currentIndex = ref(0)
  const answers = ref({})
  const isSubmitting = ref(false)
  const results = ref(null)
  const settings = ref({
    direction: 'zh_to_en',
    topic: 'daily',
    difficulty: 'intermediate'
  })

  const currentQuestion = computed(() => currentQuestions.value[currentIndex.value])
  const progress = computed(() => ((currentIndex.value + 1) / currentQuestions.value.length) * 100)
  const answeredCount = computed(() => Object.keys(answers.value).length)

  function setQuestions(questions) {
    currentQuestions.value = questions
    currentIndex.value = 0
    answers.value = {}
    results.value = null
  }

  function setAnswer(questionId, answer) {
    answers.value[questionId] = answer
  }

  function nextQuestion() {
    if (currentIndex.value < currentQuestions.value.length - 1) {
      currentIndex.value++
    }
  }

  function prevQuestion() {
    if (currentIndex.value > 0) {
      currentIndex.value--
    }
  }

  function goToQuestion(index) {
    if (index >= 0 && index < currentQuestions.value.length) {
      currentIndex.value = index
    }
  }

  function updateSettings(newSettings) {
    settings.value = { ...settings.value, ...newSettings }
  }

  function reset() {
    currentQuestions.value = []
    currentIndex.value = 0
    answers.value = {}
    isSubmitting.value = false
    results.value = null
  }

  return {
    currentQuestions,
    currentIndex,
    answers,
    isSubmitting,
    results,
    settings,
    currentQuestion,
    progress,
    answeredCount,
    setQuestions,
    setAnswer,
    nextQuestion,
    prevQuestion,
    goToQuestion,
    updateSettings,
    reset
  }
})
