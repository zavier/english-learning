<template>
  <div class="home">
    <!-- Hero Section -->
    <div class="bg-gradient-to-r from-primary-600 to-primary-800 text-white py-20">
      <div class="max-w-7xl mx-auto px-4 text-center">
        <h1 class="text-4xl md:text-5xl font-bold mb-4">
          AI 驱动的智能翻译学习
        </h1>
        <p class="text-xl text-primary-100 mb-8 max-w-2xl mx-auto">
          通过智能题目生成、实时评测反馈和自适应难度调整，提升你的中英翻译能力
        </p>
        <div class="flex justify-center space-x-4">
          <router-link
            v-if="!userStore.isAuthenticated"
            to="/register"
            class="px-8 py-3 bg-white text-primary-600 rounded-lg font-semibold hover:bg-primary-50 transition-colors"
          >
            立即开始
          </router-link>
          <router-link
            v-else
            to="/level-test"
            class="px-8 py-3 bg-white text-primary-600 rounded-lg font-semibold hover:bg-primary-50 transition-colors"
          >
            开始定级测试
          </router-link>
          <router-link
            to="/practice"
            class="px-8 py-3 border-2 border-white text-white rounded-lg font-semibold hover:bg-white/10 transition-colors"
          >
            自由练习
          </router-link>
        </div>
      </div>
    </div>

    <!-- Features -->
    <div class="max-w-7xl mx-auto px-4 py-16">
      <h2 class="text-3xl font-bold text-center text-gray-800 mb-12">核心功能</h2>
      <div class="grid md:grid-cols-3 gap-8">
        <div class="feature-card">
          <div class="feature-icon">🎯</div>
          <h3 class="text-xl font-semibold mb-2">智能题目生成</h3>
          <p class="text-gray-600">
            基于 AI 的题目生成，覆盖日常、商务、科技、旅游等多个主题领域
          </p>
        </div>
        <div class="feature-card">
          <div class="feature-icon">📊</div>
          <h3 class="text-xl font-semibold mb-2">AI 详细评测</h3>
          <p class="text-gray-600">
            多维度评分系统，从准确性、地道性、语法、词汇等方面进行全面点评
          </p>
        </div>
        <div class="feature-card">
          <div class="feature-icon">📈</div>
          <h3 class="text-xl font-semibold mb-2">自适应难度</h3>
          <p class="text-gray-600">
            根据答题表现动态调整难度，确保每道题都恰到好处
          </p>
        </div>
      </div>
    </div>

    <!-- Stats Preview -->
    <div class="bg-gray-100 py-16">
      <div class="max-w-7xl mx-auto px-4">
        <h2 class="text-3xl font-bold text-center text-gray-800 mb-12">学习效果可视化</h2>
        <div class="grid md:grid-cols-4 gap-6 text-center">
          <div class="stat-card">
            <div class="text-3xl font-bold text-primary-600">{{ stats.totalQuestions }}</div>
            <div class="text-gray-600">累计做题</div>
          </div>
          <div class="stat-card">
            <div class="text-3xl font-bold text-primary-600">{{ stats.accuracy }}%</div>
            <div class="text-gray-600">正确率</div>
          </div>
          <div class="stat-card">
            <div class="text-3xl font-bold text-primary-600">{{ stats.currentLevel }}</div>
            <div class="text-gray-600">当前等级</div>
          </div>
          <div class="stat-card">
            <div class="text-3xl font-bold text-primary-600">{{ stats.streak }}天</div>
            <div class="text-gray-600">连续学习</div>
          </div>
        </div>
      </div>
    </div>

    <!-- CTA -->
    <div class="max-w-7xl mx-auto px-4 py-16 text-center">
      <h2 class="text-3xl font-bold text-gray-800 mb-4">准备好提升翻译能力了吗？</h2>
      <p class="text-gray-600 mb-8">
        {{ userStore.isAuthenticated ? '开始今天的练习吧！' : '免费注册，立即开始学习之旅' }}
      </p>
      <router-link
        :to="userStore.isAuthenticated ? '/practice' : '/register'"
        class="inline-block px-8 py-3 bg-primary-600 text-white rounded-lg font-semibold hover:bg-primary-700 transition-colors"
      >
        {{ userStore.isAuthenticated ? '开始练习' : '免费注册' }}
      </router-link>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useUserStore } from '@/stores/user'
import { getSummary } from '@/api/stats'

const userStore = useUserStore()
const stats = ref({
  totalQuestions: 0,
  accuracy: 0,
  currentLevel: '初级',
  streak: 0
})

onMounted(async () => {
  if (userStore.isAuthenticated) {
    try {
      const response = await getSummary()
      stats.value = response.data
    } catch (error) {
      console.error('Failed to fetch stats:', error)
    }
  }
})
</script>

<style scoped>
.feature-card {
  @apply bg-white p-6 rounded-xl shadow-sm border border-gray-100 text-center hover:shadow-md transition-shadow;
}

.feature-icon {
  @apply text-4xl mb-4;
}

.stat-card {
  @apply bg-white p-6 rounded-xl shadow-sm;
}
</style>
