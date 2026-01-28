<template>
  <div class="history-container">
    <div class="page-header">
      <h2 class="text-2xl font-bold text-gray-800">学习记录</h2>
      <el-date-picker
        v-model="dateRange"
        type="daterange"
        range-separator="至"
        start-placeholder="开始日期"
        end-placeholder="结束日期"
        format="YYYY/MM/DD"
        value-format="YYYY-MM-DD"
        @change="handleDateChange"
      />
    </div>

    <el-card class="stats-card">
      <el-row :gutter="20">
        <el-col :span="6" class="text-center">
          <div class="stat-value">{{ summary.totalQuestions }}</div>
          <div class="stat-label">总做题数</div>
        </el-col>
        <el-col :span="6" class="text-center">
          <div class="stat-value">{{ summary.totalSessions }}</div>
          <div class="stat-label">练习次数</div>
        </el-col>
        <el-col :span="6" class="text-center">
          <div class="stat-value">{{ summary.accuracy }}%</div>
          <div class="stat-label">平均正确率</div>
        </el-col>
        <el-col :span="6" class="text-center">
          <div class="stat-value">{{ summary.avgScore }}</div>
          <div class="stat-label">平均得分</div>
        </el-col>
      </el-row>
    </el-card>

    <el-card class="history-list">
      <template #header>
        <div class="card-header">
          <span>练习历史</span>
          <el-select v-model="filterType" placeholder="全部类型" style="width: 150px">
            <el-option label="全部" value="all" />
            <el-option label="日常对话" value="daily" />
            <el-option label="商务沟通" value="business" />
            <el-option label="科技" value="technology" />
            <el-option label="旅游" value="travel" />
          </el-select>
        </div>
      </template>

      <div v-if="loading" class="loading-container">
        <el-icon class="is-loading" :size="24"><Loading /></el-icon>
        <span>加载中...</span>
      </div>

      <div v-else-if="history.length === 0" class="empty-container">
        <el-empty description="暂无练习记录">
          <el-button type="primary" @click="$router.push('/practice')">
            开始练习
          </el-button>
        </el-empty>
      </div>

      <div v-else class="history-items">
        <div
          v-for="item in history"
          :key="item.id"
          class="history-item"
          @click="viewDetail(item)"
        >
          <div class="item-main">
            <div class="item-header">
              <el-tag :type="getTypeTag(item.direction)">
                {{ getTypeLabel(item.topic) }}
              </el-tag>
              <span class="item-date">{{ formatDate(item.createdAt) }}</span>
            </div>
            <div class="item-info">
              <span><el-icon><Document /></el-icon> {{ item.questionCount }} 题</span>
              <span><el-icon><Clock /></el-icon> {{ item.duration }} 分钟</span>
              <span><el-icon><Trophy /></el-icon> {{ item.avgScore }} 分</span>
            </div>
          </div>
          <div class="item-score">
            <el-progress
              type="circle"
              :percentage="item.accuracy"
              :width="50"
              :stroke-width="4"
            />
          </div>
        </div>
      </div>

      <div class="pagination-container">
        <el-pagination
          v-model:current-page="currentPage"
          v-model:page-size="pageSize"
          :page-sizes="[10, 20, 50]"
          :total="total"
          layout="total, sizes, prev, pager, next"
          @size-change="fetchHistory"
          @current-change="fetchHistory"
        />
      </div>
    </el-card>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { getHistory } from '@/api/stats'
import { getQuestionHistory } from '@/api/questions'
import dayjs from 'dayjs'
import { Loading, Document, Clock, Trophy } from '@element-plus/icons-vue'

const loading = ref(false)
const history = ref([])
const summary = reactive({
  totalQuestions: 0,
  totalSessions: 0,
  accuracy: 0,
  avgScore: 0
})

const dateRange = ref([])
const filterType = ref('all')
const currentPage = ref(1)
const pageSize = ref(10)
const total = ref(0)

onMounted(() => {
  fetchSummary()
  fetchHistory()
})

const fetchSummary = async () => {
  try {
    const response = await getHistory({ limit: 1 })
    const data = response.data
    summary.totalQuestions = data.totalQuestions || 0
    summary.totalSessions = data.totalSessions || 0
    summary.accuracy = data.accuracy || 0
    summary.avgScore = data.avgScore || 0
  } catch (error) {
    console.error('Failed to fetch summary:', error)
  }
}

const fetchHistory = async () => {
  loading.value = true
  try {
    const params = {
      page: currentPage.value,
      limit: pageSize.value,
      type: filterType.value !== 'all' ? filterType.value : undefined
    }

    if (dateRange.value && dateRange.value.length === 2) {
      params.startDate = dateRange.value[0]
      params.endDate = dateRange.value[1]
    }

    const response = await getQuestionHistory(params)
    history.value = response.data.items
    total.value = response.data.total
  } catch (error) {
    console.error('Failed to fetch history:', error)
  } finally {
    loading.value = false
  }
}

const handleDateChange = () => {
  currentPage.value = 1
  fetchHistory()
}

const viewDetail = (item) => {
  // 跳转到详情页
  console.log('View detail:', item)
}

const formatDate = (date) => {
  return dayjs(date).format('YYYY年M月D日 HH:mm')
}

const getTypeTag = (direction) => {
  return direction === 'zh_to_en' ? 'primary' : 'success'
}

const getTypeLabel = (topic) => {
  const labels = {
    daily: '日常',
    business: '商务',
    technology: '科技',
    travel: '旅游',
    academic: '学术',
    literature: '文学'
  }
  return labels[topic] || topic
}
</script>

<style scoped>
.history-container {
  @apply max-w-4xl mx-auto py-8 px-4;
}

.page-header {
  @apply flex justify-between items-center mb-6;
}

.stats-card {
  @apply mb-6;
}

.stat-value {
  @apply text-3xl font-bold text-primary-600;
}

.stat-label {
  @apply text-sm text-gray-500 mt-1;
}

.history-list {
  @apply min-h-[400px];
}

.card-header {
  @apply flex justify-between items-center;
}

.loading-container,
.empty-container {
  @apply flex flex-col items-center justify-center py-12 text-gray-500;
}

.history-items {
  @apply space-y-4;
}

.history-item {
  @apply flex justify-between items-center p-4 border border-gray-200 rounded-lg hover:border-primary-300 hover:bg-primary-50 cursor-pointer transition-colors;
}

.item-main {
  @apply flex-1;
}

.item-header {
  @apply flex items-center gap-3 mb-2;
}

.item-date {
  @apply text-sm text-gray-500;
}

.item-info {
  @apply flex gap-4 text-sm text-gray-600;
}

.item-info span {
  @apply flex items-center gap-1;
}

.pagination-container {
  @apply mt-6 flex justify-end;
}
</style>
