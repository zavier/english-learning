<template>
  <div class="level-test-container">
    <!-- 开始页面 -->
    <div v-if="status === 'idle'" class="start-page">
      <el-card class="intro-card">
        <template #header>
          <div class="card-header">
            <h2>英语能力定级测试</h2>
          </div>
        </template>

        <div class="intro-content">
          <div class="intro-item">
            <span class="icon">📝</span>
            <div>
              <h3>15道精选题目</h3>
              <p>涵盖不同难度级别，全面评估你的翻译能力</p>
            </div>
          </div>
          <div class="intro-item">
            <span class="icon">🎯</span>
            <div>
              <h3>AI 智能评测</h3>
              <p>实时评测反馈，精准定位你的能力水平</p>
            </div>
          </div>
          <div class="intro-item">
            <span class="icon">📊</span>
            <div>
              <h3>个性化推荐</h3>
              <p>根据测试结果推荐适合你的学习路径</p>
            </div>
          </div>
        </div>

        <el-divider />

        <div class="test-info">
          <p><el-icon><Clock /></el-icon> 预计用时：5-10 分钟</p>
          <p><el-icon><Finished /></el-icon> 题目数量：15 题</p>
          <p><el-icon><Trophy /></el-icon> 题型：中译英 / 英译中混合</p>
        </div>

        <div class="start-action">
          <el-button type="primary" size="large" @click="startTest">
            开始测试
          </el-button>
        </div>
      </el-card>
    </div>

    <!-- 测试进行中 -->
    <div v-else-if="status === 'testing'" class="testing-page">
      <div class="test-header">
        <div class="test-progress">
          <span>测试进度: {{ currentIndex + 1 }} / {{ totalQuestions }}</span>
          <el-progress
            :percentage="progressPercentage"
            :stroke-width="8"
            class="progress-bar"
          />
        </div>
        <el-tag :type="getDifficultyTag(currentDifficulty)">
          {{ getDifficultyLabel(currentDifficulty) }}
        </el-tag>
      </div>

      <el-card class="question-card">
        <div class="direction-badge">
          <span v-if="isZhToEn">🇨🇳 → 🇺🇸 中译英</span>
          <span v-else>🇺🇸 → 🇨🇳 英译中</span>
        </div>

        <div class="source-text">
          <p>{{ currentQuestion.source }}</p>
        </div>

        <el-divider content-position="center">请翻译</el-divider>

        <el-input
          v-model="userAnswer"
          type="textarea"
          :rows="4"
          placeholder="请输入你的翻译..."
          @input="saveAnswer"
        />

        <div class="action-buttons">
          <el-button
            @click="nextQuestion"
            :type="isLastQuestion ? 'success' : 'primary'"
          >
            {{ isLastQuestion ? '完成测试' : '下一题' }}
            <el-icon><ArrowRight /></el-icon>
          </el-button>
        </div>
      </el-card>
    </div>

    <!-- 测试结果 -->
    <div v-else-if="status === 'completed'" class="result-page">
      <el-card class="result-card">
        <template #header>
          <div class="result-header">
            <h2>测试完成！</h2>
          </div>
        </template>

        <div class="result-content">
          <div class="level-badge">
            <div class="level-circle" :class="result.level">
              <span class="level-name">{{ result.levelName }}</span>
              <span class="level-score">{{ result.score }}</span>
            </div>
          </div>

          <div class="result-stats">
            <div class="stat-item">
              <span class="stat-value">{{ result.correct }}</span>
              <span class="stat-label">正确题目</span>
            </div>
            <div class="stat-item">
              <span class="stat-value">{{ result.accuracy }}%</span>
              <span class="stat-label">正确率</span>
            </div>
            <div class="stat-item">
              <span class="stat-value">{{ result.elo }}</span>
              <span class="stat-label">能力评分</span>
            </div>
          </div>

          <el-divider />

          <div class="recommendation">
            <h3>学习建议</h3>
            <p>{{ result.recommendation }}</p>
          </div>

          <div class="result-actions">
            <el-button type="primary" size="large" @click="startPractice">
              开始学习
            </el-button>
            <el-button size="large" @click="viewDetails">
              查看详情
            </el-button>
          </div>
        </div>
      </el-card>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { getLevelTest, submitAnswer } from '@/api/questions'
import { ElMessage } from 'element-plus'
import { Clock, Finished, Trophy, ArrowRight } from '@element-plus/icons-vue'

const router = useRouter()

const status = ref('idle') // idle, testing, completed
const questions = ref([])
const currentIndex = ref(0)
const answers = ref({})
const userAnswer = ref('')
const result = ref(null)

const totalQuestions = 15

const currentQuestion = computed(() => questions.value[currentIndex.value])
const isLastQuestion = computed(() => currentIndex.value === totalQuestions - 1)
const isZhToEn = computed(() => currentQuestion.value?.direction === 'zh_to_en')
const currentDifficulty = computed(() => {
  if (!currentQuestion.value) return 'intermediate'
  return currentQuestion.value.difficulty || 'intermediate'
})
const progressPercentage = computed(() => {
  return Math.round(((currentIndex.value + 1) / totalQuestions) * 100 * 10) / 10
})

onMounted(async () => {
  // 预加载测试题目
  try {
    await loadTestQuestions()
  } catch (error) {
    console.error('Failed to load test questions:', error)
  }
})

const loadTestQuestions = async () => {
  const response = await getLevelTest()
  questions.value = response.data.questions
}

const startTest = () => {
  if (questions.value.length === 0) {
    loadTestQuestions().then(() => {
      status.value = 'testing'
    })
  } else {
    status.value = 'testing'
  }
}

const saveAnswer = () => {
  if (currentQuestion.value) {
    answers.value[currentQuestion.value.id] = userAnswer.value
  }
}

const nextQuestion = async () => {
  saveAnswer()

  if (isLastQuestion.value) {
    await submitTest()
  } else {
    currentIndex.value++
    userAnswer.value = answers.value[questions.value[currentIndex.value].id] || ''
  }
}

const submitTest = async () => {
  try {
    const submissions = questions.value.map((q, index) => ({
      questionId: q.id,
      userAnswer: answers.value[q.id] || '',
      order: index + 1
    }))

    const response = await submitAnswer({
      type: 'level_test',
      submissions
    })

    result.value = response.data
    status.value = 'completed'
  } catch (error) {
    console.error('Failed to submit test:', error)
    ElMessage.error('提交测试失败，请稍后重试')
  }
}

const startPractice = () => {
  router.push('/practice')
}

const viewDetails = () => {
  // 可以跳转到详情页或显示详情弹窗
  ElMessage.info('详情功能开发中')
}

const getDifficultyTag = (difficulty) => {
  const tags = {
    beginner: 'success',
    intermediate: 'warning',
    advanced: 'danger'
  }
  return tags[difficulty] || 'info'
}

const getDifficultyLabel = (difficulty) => {
  const labels = {
    beginner: '初级',
    intermediate: '中级',
    advanced: '高级'
  }
  return labels[difficulty] || difficulty
}
</script>

<style scoped>
.level-test-container {
  @apply max-w-3xl mx-auto py-8 px-4;
}

.intro-card {
  @apply max-w-xl mx-auto;
}

.card-header h2 {
  @apply text-xl font-bold text-gray-800;
}

.intro-content {
  @apply space-y-4;
}

.intro-item {
  @apply flex items-start gap-4;
}

.intro-item .icon {
  @apply text-2xl;
}

.intro-item h3 {
  @apply font-semibold text-gray-700;
}

.intro-item p {
  @apply text-sm text-gray-500;
}

.test-info {
  @apply space-y-2 text-gray-600;
}

.test-info p {
  @apply flex items-center gap-2;
}

.start-action {
  @apply mt-6 text-center;
}

.testing-page {
  @apply space-y-4;
}

.test-header {
  @apply flex justify-between items-center;
}

.test-progress {
  @apply flex-1 mr-4;
}

.progress-bar {
  @apply mt-2;
}

.direction-badge {
  @apply inline-block px-3 py-1 bg-primary-100 text-primary-700 rounded-full text-sm font-medium mb-4;
}

.source-text {
  @apply text-xl text-gray-800 font-medium py-4 bg-gray-50 rounded-lg px-6;
}

.action-buttons {
  @apply mt-6 text-right;
}

.result-card {
  @apply max-w-xl mx-auto;
}

.result-header h2 {
  @apply text-xl font-bold text-gray-800;
}

.result-content {
  @apply text-center;
}

.level-badge {
  @apply my-6;
}

.level-circle {
  @apply w-40 h-40 rounded-full flex flex-col items-center justify-center mx-auto;

  &.beginner {
    @apply bg-green-100 text-green-700;
  }

  &.intermediate {
    @apply bg-yellow-100 text-yellow-700;
  }

  &.advanced {
    @apply bg-red-100 text-red-700;
  }
}

.level-name {
  @apply text-2xl font-bold;
}

.level-score {
  @apply text-sm opacity-75;
}

.result-stats {
  @apply flex justify-center gap-8 my-6;
}

.stat-item {
  @apply text-center;
}

.stat-value {
  @apply block text-2xl font-bold text-primary-600;
}

.stat-label {
  @apply text-sm text-gray-500;
}

.recommendation {
  @apply text-left bg-gray-50 p-4 rounded-lg;
}

.recommendation h3 {
  @apply font-semibold mb-2;
}

.result-actions {
  @apply flex justify-center gap-4 mt-6;
}
</style>
