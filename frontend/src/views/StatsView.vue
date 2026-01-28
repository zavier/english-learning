<template>
  <div class="stats-container">
    <div class="page-header">
      <h2 class="text-2xl font-bold text-gray-800">学习统计</h2>
      <el-radio-group v-model="timeRange" size="default">
        <el-radio-button label="week">本周</el-radio-button>
        <el-radio-button label="month">本月</el-radio-button>
        <el-radio-button label="all">全部</el-radio-button>
      </el-radio-group>
    </div>

    <!-- 概览卡片 -->
    <el-row :gutter="20" class="overview-cards">
      <el-col :span="6">
        <el-card class="stat-card">
          <div class="stat-icon bg-blue-100 text-blue-600">
            <el-icon :size="24"><Document /></el-icon>
          </div>
          <div class="stat-content">
            <div class="stat-value">{{ overview.totalQuestions }}</div>
            <div class="stat-label">累计做题</div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card class="stat-card">
          <div class="stat-icon bg-green-100 text-green-600">
            <el-icon :size="24"><Trophy /></el-icon>
          </div>
          <div class="stat-content">
            <div class="stat-value">{{ overview.accuracy }}%</div>
            <div class="stat-label">正确率</div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card class="stat-card">
          <div class="stat-icon bg-yellow-100 text-yellow-600">
            <el-icon :size="24"><TrendCharts /></el-icon>
          </div>
          <div class="stat-content">
            <div class="stat-value">{{ overview.currentLevel }}</div>
            <div class="stat-label">当前等级</div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card class="stat-card">
          <div class="stat-icon bg-purple-100 text-purple-600">
            <el-icon :size="24"><Medal /></el-icon>
          </div>
          <div class="stat-content">
            <div class="stat-value">{{ overview.streak }}</div>
            <div class="stat-label">连续学习(天)</div>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <!-- 图表区域 -->
    <el-row :gutter="20" class="chart-section">
      <el-col :span="16">
        <el-card>
          <template #header>
            <div class="card-header">
              <span>学习进度趋势</span>
            </div>
          </template>
          <div class="chart-container">
            <Line v-if="chartData" :data="chartData" :options="chartOptions" />
          </div>
        </el-card>
      </el-col>
      <el-col :span="8">
        <el-card>
          <template #header>
            <div class="card-header">
              <span>各主题正确率</span>
            </div>
          </template>
          <div class="chart-container">
            <Doughnut v-if="topicChartData" :data="topicChartData" :options="doughnutOptions" />
          </div>
        </el-card>
      </el-col>
    </el-row>

    <!-- 薄弱点分析 -->
    <el-card class="weakness-section">
      <template #header>
        <div class="card-header">
          <span>薄弱点分析</span>
        </div>
      </template>

      <div v-if="weaknesses.length === 0" class="empty-state">
        <el-empty description="数据不足，暂时无法分析薄弱点" />
      </div>

      <div v-else class="weakness-list">
        <div v-for="(item, index) in weaknesses" :key="index" class="weakness-item">
          <div class="weakness-header">
            <span class="weakness-name">{{ item.topic }}</span>
            <span class="weakness-score" :class="getScoreClass(item.accuracy)">
              {{ item.accuracy }}%
            </span>
          </div>
          <el-progress
            :percentage="item.accuracy"
            :stroke-width="8"
            :color="getProgressColor(item.accuracy)"
          />
          <div class="weakness-tips">
            <el-tag
              v-for="tip in item.tips"
              :key="tip"
              size="small"
              class="mr-2"
            >
              {{ tip }}
            </el-tag>
          </div>
        </div>
      </div>
    </el-card>

    <!-- 能力成长曲线 -->
    <el-card class="progress-section">
      <template #header>
        <div class="card-header">
          <span>能力成长曲线</span>
        </div>
      </template>

      <div class="elo-progress">
        <div class="elo-levels">
          <div class="elo-item" v-for="level in eloLevels" :key="level.name">
            <div class="elo-badge" :class="{ active: userElo >= level.min }">
              {{ level.name }}
            </div>
            <div class="elo-range">{{ level.min }}-{{ level.max }}</div>
          </div>
        </div>
        <div class="elo-bar-container">
          <el-progress
            :percentage="getEloPercentage()"
            :stroke-width="12"
            :color="getEloColor()"
            class="elo-progress-bar"
          />
          <div class="elo-current">
            <span>当前 ELO: {{ userElo }}</span>
          </div>
        </div>
      </div>
    </el-card>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import { Line, Doughnut } from 'vue-chartjs'
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  ArcElement,
  Title,
  Tooltip,
  Legend,
  Filler
} from 'chart.js'
import { getSummary, getProgressData, getAccuracyByTopic, getWeaknesses } from '@/api/stats'
import { Document, TrendCharts, Medal, Trophy } from '@element-plus/icons-vue'

ChartJS.register(
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  ArcElement,
  Title,
  Tooltip,
  Legend,
  Filler
)

const timeRange = ref('week')
const loading = ref(true)

const overview = reactive({
  totalQuestions: 0,
  accuracy: 0,
  currentLevel: '初级',
  streak: 0
})

const userElo = ref(1200)
const weaknesses = ref([])
const progressData = ref([])

const chartData = computed(() => {
  if (progressData.value.length === 0) return null

  return {
    labels: progressData.value.map(p => p.date),
    datasets: [
      {
        label: '正确率',
        data: progressData.value.map(p => p.accuracy),
        borderColor: '#0ea5e9',
        backgroundColor: 'rgba(14, 165, 233, 0.1)',
        fill: true,
        tension: 0.4
      },
      {
        label: '平均分',
        data: progressData.value.map(p => p.avgScore),
        borderColor: '#22c55e',
        backgroundColor: 'rgba(34, 197, 94, 0.1)',
        fill: true,
        tension: 0.4
      }
    ]
  }
})

const chartOptions = {
  responsive: true,
  maintainAspectRatio: false,
  plugins: {
    legend: {
      position: 'top'
    }
  },
  scales: {
    y: {
      min: 0,
      max: 100
    }
  }
}

const topicChartData = computed(() => {
  const topics = [
    { name: '日常对话', accuracy: 85, color: '#0ea5e9' },
    { name: '商务沟通', accuracy: 72, color: '#22c55e' },
    { name: '科技', accuracy: 68, color: '#f59e0b' },
    { name: '旅游', accuracy: 90, color: '#8b5cf6' }
  ]

  return {
    labels: topics.map(t => t.name),
    datasets: [{
      data: topics.map(t => t.accuracy),
      backgroundColor: topics.map(t => t.color)
    }]
  }
})

const doughnutOptions = {
  responsive: true,
  maintainAspectRatio: false,
  plugins: {
    legend: {
      position: 'bottom'
    }
  }
}

const eloLevels = [
  { name: '入门', min: 0, max: 999 },
  { name: '初级', min: 1000, max: 1299 },
  { name: '中级', min: 1300, max: 1599 },
  { name: '高级', min: 1600, max: 1899 },
  { name: '精通', min: 1900, max: 3000 }
]

onMounted(async () => {
  await fetchData()
})

const fetchData = async () => {
  loading.value = true
  try {
    const [summaryRes, progressRes, topicRes, weaknessRes] = await Promise.all([
      getSummary(),
      getProgressData({ range: timeRange.value }),
      getAccuracyByTopic(),
      getWeaknesses()
    ])

    Object.assign(overview, summaryRes.data)
    progressData.value = progressRes.data
    weaknesses.value = weaknessRes.data
    userElo.value = summaryRes.data.elo || 1200
  } catch (error) {
    console.error('Failed to fetch stats:', error)
  } finally {
    loading.value = false
  }
}

const getScoreClass = (accuracy) => {
  if (accuracy >= 80) return 'text-green-600'
  if (accuracy >= 60) return 'text-yellow-600'
  return 'text-red-600'
}

const getProgressColor = (accuracy) => {
  if (accuracy >= 80) return '#22c55e'
  if (accuracy >= 60) return '#f59e0b'
  return '#ef4444'
}

const getEloPercentage = () => {
  const maxElo = 3000
  return Math.min((userElo.value / maxElo) * 100, 100)
}

const getEloColor = () => {
  if (userElo.value < 1000) return '#6b7280'
  if (userElo.value < 1300) return '#22c55e'
  if (userElo.value < 1600) return '#0ea5e9'
  if (userElo.value < 1900) return '#8b5cf6'
  return '#f59e0b'
}
</script>

<style scoped>
.stats-container {
  @apply max-w-6xl mx-auto py-8 px-4;
}

.page-header {
  @apply flex justify-between items-center mb-6;
}

.overview-cards {
  @apply mb-6;
}

.stat-card {
  @apply flex items-center gap-4;
}

.stat-icon {
  @apply w-12 h-12 rounded-full flex items-center justify-center;
}

.stat-value {
  @apply text-2xl font-bold text-gray-800;
}

.stat-label {
  @apply text-sm text-gray-500;
}

.chart-section {
  @apply mb-6;
}

.chart-container {
  @apply h-64;
}

.card-header {
  @apply font-semibold text-gray-700;
}

.weakness-section {
  @apply mb-6;
}

.weakness-list {
  @apply grid md:grid-cols-2 gap-6;
}

.weakness-item {
  @apply p-4 bg-gray-50 rounded-lg;
}

.weakness-header {
  @apply flex justify-between items-center mb-2;
}

.weakness-name {
  @apply font-semibold text-gray-700;
}

.weakness-tips {
  @apply mt-3;
}

.progress-section {
  @apply min-h-[200px];
}

.elo-progress {
  @apply py-4;
}

.elo-levels {
  @apply flex justify-between mb-4;
}

.elo-item {
  @apply text-center;
}

.elo-badge {
  @apply px-3 py-1 rounded-full text-sm font-medium bg-gray-200 text-gray-600;

  &.active {
    @apply bg-primary-100 text-primary-600;
  }
}

.elo-range {
  @apply text-xs text-gray-500 mt-1;
}

.elo-bar-container {
  @apply relative;
}

.elo-progress-bar {
  @apply h-4;
}

.elo-current {
  @apply text-center mt-2 text-gray-600 font-medium;
}

.empty-state {
  @apply py-8;
}
</style>
