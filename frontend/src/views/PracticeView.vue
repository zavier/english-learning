<template>
  <div class="practice-container">
    <!-- 设置区域 -->
    <div v-if="!practiceStore.currentQuestions.length" class="settings-section">
      <h2 class="text-2xl font-bold text-gray-800 mb-8">翻译练习设置</h2>

      <div class="settings-grid">
        <el-card class="setting-card">
          <template #header>
            <div class="card-header">
              <span>翻译方向</span>
            </div>
          </template>
          <el-radio-group v-model="settings.direction" class="direction-options">
            <el-radio-button label="zh_to_en">
              <span class="flex items-center gap-2">
                <span>🇨🇳</span>
                <span>中译英</span>
              </span>
            </el-radio-button>
            <el-radio-button label="en_to_zh">
              <span class="flex items-center gap-2">
                <span>🇺🇸</span>
                <span>英译中</span>
              </span>
            </el-radio-button>
          </el-radio-group>
        </el-card>

        <el-card class="setting-card">
          <template #header>
            <div class="card-header">
              <span>主题领域</span>
            </div>
          </template>
          <el-select v-model="settings.topic" placeholder="选择主题" class="w-full">
            <el-option
              v-for="topic in topics"
              :key="topic.value"
              :label="topic.label"
              :value="topic.value"
            />
          </el-select>
        </el-card>

        <el-card class="setting-card">
          <template #header>
            <div class="card-header">
              <span>难度级别</span>
            </div>
          </template>
          <el-radio-group v-model="settings.difficulty" class="difficulty-options">
            <el-radio-button
              v-for="level in difficultyLevels"
              :key="level.value"
              :label="level.value"
            >
              {{ level.label }}
            </el-radio-button>
          </el-radio-group>
        </el-card>

        <el-card class="setting-card">
          <template #header>
            <div class="card-header">
              <span>题目数量</span>
            </div>
          </template>
          <el-slider v-model="settings.quantity" :min="5" :max="20" :step="5" show-input />
        </el-card>
      </div>

      <div class="mt-8 text-center">
        <el-button
          type="primary"
          size="large"
          :loading="loading"
          @click="startPractice"
        >
          开始练习
        </el-button>
      </div>
    </div>

    <!-- 练习区域 -->
    <div v-else class="exercise-section">
      <!-- 进度条 -->
      <div class="progress-bar">
        <div class="progress-info">
          <span>第 {{ practiceStore.currentIndex + 1 }} 题 / 共 {{ practiceStore.currentQuestions.length }} 题</span>
          <span>已回答 {{ practiceStore.answeredCount }} 题</span>
        </div>
        <el-progress
          :percentage="practiceStore.progress"
          :stroke-width="8"
          :show-text="false"
        />
      </div>

      <!-- 题目导航 -->
      <div class="question-nav">
        <el-button
          v-for="(q, index) in practiceStore.currentQuestions"
          :key="q.id"
          :type="getNavButtonType(index)"
          :class="['nav-btn', { active: index === practiceStore.currentIndex }]"
          @click="practiceStore.goToQuestion(index)"
        >
          {{ index + 1 }}
        </el-button>
      </div>

      <!-- 题目内容 -->
      <el-card class="question-card">
        <template #header>
          <div class="question-header">
            <el-tag :type="getDifficultyType(practiceStore.currentQuestion.difficulty)">
              {{ getDifficultyLabel(practiceStore.currentQuestion.difficulty) }}
            </el-tag>
            <el-tag>{{ getTopicLabel(practiceStore.currentQuestion.topic) }}</el-tag>
          </div>
        </template>

        <div class="source-text">
          <span class="label">{{ settings.direction === 'zh_to_en' ? '中文原文' : '英文原文' }}:</span>
          <p class="text">{{ practiceStore.currentQuestion.source }}</p>
        </div>

        <el-divider content-position="center">请翻译</el-divider>

        <el-input
          v-model="currentAnswer"
          type="textarea"
          :rows="4"
          placeholder="请输入您的翻译..."
          @input="handleAnswerInput"
        />

        <div class="action-buttons">
          <el-button @click="practiceStore.prevQuestion" :disabled="practiceStore.currentIndex === 0">
            <el-icon><ArrowLeft /></el-icon>
            上一题
          </el-button>

          <el-button
            v-if="!isLastQuestion"
            type="primary"
            @click="nextWithSave"
          >
            下一题
            <el-icon><ArrowRight /></el-icon>
          </el-button>

          <el-button
            v-else
            type="success"
            :loading="submitting"
            @click="submitAll"
          >
            提交评测
            <el-icon><Check /></el-icon>
          </el-button>
        </div>
      </el-card>
    </div>

    <!-- 结果展示 -->
    <el-dialog
      v-model="showResults"
      title="练习结果"
      width="80%"
      :close-on-click-modal="false"
    >
      <div v-if="results" class="results-content">
        <div class="results-summary">
          <div class="score-circle">
            <el-progress
              type="circle"
              :percentage="results.averageScore"
              :width="150"
              :stroke-width="10"
            />
          </div>
          <div class="score-details">
            <h3>评测统计</h3>
            <p>总题数: {{ results.total }}</p>
            <p>正确: {{ results.correct }}</p>
            <p>平均分: {{ results.averageScore }}分</p>
          </div>
        </div>

        <el-tabs v-model="activeTab">
          <el-tab-pane label="详细点评" name="feedback">
            <div v-for="item in results.items" :key="item.questionId" class="feedback-item">
              <div class="feedback-header">
                <span class="question-number">第 {{ item.order }} 题</span>
                <el-tag :type="getScoreType(item.score)">{{ item.score }}分</el-tag>
              </div>
              <div class="feedback-body">
                <p><strong>原文:</strong> {{ item.source }}</p>
                <p><strong>你的答案:</strong> {{ item.userAnswer }}</p>
                <p><strong>参考译文:</strong> {{ item.reference }}</p>
                <el-divider content-position="left">AI 点评</el-divider>
                <div class="ai-feedback" v-html="item.feedback"></div>
              </div>
            </div>
          </el-tab-pane>
          <el-tab-pane label="错题本" name="mistakes">
            <div v-if="mistakes.length === 0" class="no-mistakes">
              恭喜！本次练习没有错误，继续保持！
            </div>
            <div v-else v-for="item in mistakes" :key="item.questionId" class="mistake-item">
              <div class="mistake-header">
                <span>第 {{ item.order }} 题</span>
                <span class="score">{{ item.score }}分</span>
              </div>
              <p class="mistake-text">{{ item.source }}</p>
              <p class="your-answer">你的答案: {{ item.userAnswer }}</p>
              <p class="correct-answer">正确答案: {{ item.reference }}</p>
            </div>
          </el-tab-pane>
        </el-tabs>
      </div>

      <template #footer>
        <el-button @click="showResults = false">关闭</el-button>
        <el-button type="primary" @click="restart">再练一次</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import { usePracticeStore } from '@/stores/practice'
import { generateQuestions } from '@/api/questions'
import { evaluateTranslation } from '@/api/evaluation'
import { ElMessage } from 'element-plus'
import { ArrowLeft, ArrowRight, Check } from '@element-plus/icons-vue'

const practiceStore = usePracticeStore()

const loading = ref(false)
const submitting = ref(false)
const showResults = ref(false)
const activeTab = ref('feedback')
const currentAnswer = ref('')

const settings = reactive({
  direction: 'zh_to_en',
  topic: 'daily',
  difficulty: 'intermediate',
  quantity: 10
})

const results = ref(null)

const topics = [
  { value: 'daily', label: '日常对话' },
  { value: 'business', label: '商务沟通' },
  { value: 'technology', label: '科技' },
  { value: 'travel', label: '旅游' },
  { value: 'academic', label: '学术' },
  { value: 'literature', label: '文学' }
]

const difficultyLevels = [
  { value: 'beginner', label: '初级' },
  { value: 'intermediate', label: '中级' },
  { value: 'advanced', label: '高级' }
]

const isLastQuestion = computed(() => {
  return practiceStore.currentIndex === practiceStore.currentQuestions.length - 1
})

const mistakes = computed(() => {
  if (!results.value) return []
  return results.value.items.filter(item => item.score < 60)
})

onMounted(() => {
  if (practiceStore.currentQuestions.length > 0) {
    const firstQ = practiceStore.currentQuestions[0]
    currentAnswer.value = practiceStore.answers[firstQ.id] || ''
  }
})

const startPractice = async () => {
  loading.value = true
  try {
    const response = await generateQuestions({
      direction: settings.direction,
      topic: settings.topic,
      difficulty: settings.difficulty,
      quantity: settings.quantity
    })

    practiceStore.setQuestions(response.data.questions)
    practiceStore.updateSettings({
      direction: settings.direction,
      topic: settings.topic,
      difficulty: settings.difficulty
    })

    if (response.data.questions.length > 0) {
      currentAnswer.value = ''
    }
  } catch (error) {
    console.error('Failed to generate questions:', error)
    ElMessage.error('生成题目失败，请稍后重试')
  } finally {
    loading.value = false
  }
}

const handleAnswerInput = () => {
  const questionId = practiceStore.currentQuestion.id
  practiceStore.setAnswer(questionId, currentAnswer.value)
}

const nextWithSave = () => {
  handleAnswerInput()
  practiceStore.nextQuestion()
  currentAnswer.value = practiceStore.answers[practiceStore.currentQuestion.id] || ''
}

const submitAll = async () => {
  handleAnswerInput()

  submitting.value = true
  try {
    const submissions = practiceStore.currentQuestions.map((q, index) => ({
      question_id: q.id,
      user_answer: practiceStore.answers[q.id] || '',
      order: index + 1
    }))

    const response = await evaluateTranslation({
      direction: settings.direction,
      submissions
    })

    results.value = response.data
    showResults.value = true
  } catch (error) {
    console.error('Failed to evaluate:', error)
    ElMessage.error('评测失败，请稍后重试')
  } finally {
    submitting.value = false
  }
}

const restart = () => {
  showResults.value = false
  results.value = null
  practiceStore.reset()
  currentAnswer.value = ''
}

const getNavButtonType = (index) => {
  const answer = practiceStore.answers[practiceStore.currentQuestions[index].id]
  if (index === practiceStore.currentIndex) return 'primary'
  if (answer) return 'success'
  return 'info'
}

const getDifficultyType = (difficulty) => {
  const types = {
    beginner: 'success',
    intermediate: 'warning',
    advanced: 'danger'
  }
  return types[difficulty] || 'info'
}

const getDifficultyLabel = (difficulty) => {
  const labels = {
    beginner: '初级',
    intermediate: '中级',
    advanced: '高级'
  }
  return labels[difficulty] || difficulty
}

const getTopicLabel = (topic) => {
  const found = topics.find(t => t.value === topic)
  return found ? found.label : topic
}

const getScoreType = (score) => {
  if (score >= 80) return 'success'
  if (score >= 60) return 'warning'
  return 'danger'
}
</script>

<style scoped>
.practice-container {
  @apply max-w-4xl mx-auto py-8 px-4;
}

.settings-grid {
  @apply grid md:grid-cols-2 gap-6;
}

.setting-card {
  @apply h-full;
}

.card-header {
  @apply font-semibold text-gray-700;
}

.direction-options,
.difficulty-options {
  @apply w-full justify-center;
}

.progress-bar {
  @apply mb-6;
}

.progress-info {
  @apply flex justify-between text-sm text-gray-600 mb-2;
}

.question-nav {
  @apply flex flex-wrap gap-2 mb-6;
}

.nav-btn {
  @apply w-10 h-10 rounded-full flex items-center justify-center p-0;
}

.nav-btn.active {
  @apply ring-2 ring-primary-500 ring-offset-2;
}

.question-card {
  @apply mb-6;
}

.question-header {
  @apply flex gap-2;
}

.source-text {
  @apply mb-4;
}

.source-text .label {
  @apply text-sm text-gray-500 block mb-1;
}

.source-text .text {
  @apply text-lg text-gray-800 font-medium;
}

.action-buttons {
  @apply flex justify-between mt-6;
}

.results-content {
  @apply max-h-[60vh] overflow-y-auto;
}

.results-summary {
  @apply flex items-center gap-8 mb-8 p-6 bg-gray-50 rounded-lg;
}

.score-circle {
  @apply flex-shrink-0;
}

.score-details {
  @apply flex-1;
}

.score-details h3 {
  @apply text-xl font-bold mb-4;
}

.feedback-item {
  @apply border-b border-gray-200 py-4 last:border-0;
}

.feedback-header {
  @apply flex justify-between items-center mb-2;
}

.question-number {
  @apply font-semibold text-gray-700;
}

.feedback-body p {
  @apply mb-2 text-gray-600;
}

.ai-feedback {
  @apply bg-gray-50 p-4 rounded-lg text-gray-700;
}

.mistake-item {
  @apply border-l-4 border-red-500 pl-4 py-3 mb-4 bg-red-50 rounded-r-lg;
}

.mistake-header {
  @apply flex justify-between font-semibold mb-2;
}

.score {
  @apply text-red-600 font-bold;
}

.mistake-text {
  @apply text-gray-800 mb-2;
}

.your-answer {
  @apply text-red-600 text-sm mb-1;
}

.correct-answer {
  @apply text-green-600 text-sm;
}

.no-mistakes {
  @apply text-center text-gray-500 py-8;
}
</style>
