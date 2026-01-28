<template>
  <el-config-provider :locale="locale">
    <div class="min-h-screen bg-gray-50">
      <nav v-if="!isAuthPage" class="bg-white shadow-sm border-b border-gray-200">
        <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div class="flex justify-between h-16">
            <div class="flex items-center">
              <router-link to="/" class="flex items-center space-x-2">
                <span class="text-2xl">📚</span>
                <span class="text-xl font-bold text-primary-600">英语翻译学习</span>
              </router-link>
            </div>
            <div class="flex items-center space-x-4">
              <router-link
                v-for="item in navItems"
                :key="item.path"
                :to="item.path"
                class="px-3 py-2 rounded-md text-sm font-medium text-gray-700 hover:text-primary-600 hover:bg-gray-100 transition-colors"
                active-class="text-primary-600 bg-primary-50"
              >
                {{ item.name }}
              </router-link>
              <el-dropdown trigger="click" @command="handleCommand">
                <span class="el-dropdown-link flex items-center cursor-pointer">
                  <el-avatar :size="32" :src="userStore.avatar">
                    {{ userStore.user?.email?.charAt(0)?.toUpperCase() }}
                  </el-avatar>
                </span>
                <template #dropdown>
                  <el-dropdown-menu>
                    <el-dropdown-item command="profile">
                      <el-icon><User /></el-icon>
                      个人资料
                    </el-dropdown-item>
                    <el-dropdown-item command="stats">
                      <el-icon><TrendCharts /></el-icon>
                      学习统计
                    </el-dropdown-item>
                    <el-dropdown-item divided command="logout">
                      <el-icon><SwitchButton /></el-icon>
                      退出登录
                    </el-dropdown-item>
                  </el-dropdown-menu>
                </template>
              </el-dropdown>
            </div>
          </div>
        </div>
      </nav>

      <main>
        <router-view v-slot="{ Component }">
          <transition name="fade" mode="out-in">
            <component :is="Component" />
          </transition>
        </router-view>
      </main>

      <footer v-if="!isAuthPage" class="bg-white border-t border-gray-200 mt-auto">
        <div class="max-w-7xl mx-auto py-6 px-4 text-center text-gray-500 text-sm">
          © 2024 英语翻译学习 - AI 驱动智能翻译练习平台
        </div>
      </footer>
    </div>
  </el-config-provider>
</template>

<script setup>
import { computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useUserStore } from '@/stores/user'
import { User, SwitchButton, TrendCharts } from '@element-plus/icons-vue'
import zhCn from 'element-plus/es/locale/lang/zh-cn'

const locale = zhCn
const route = useRoute()
const router = useRouter()
const userStore = useUserStore()

const isAuthPage = computed(() => {
  return ['/login', '/register'].includes(route.path)
})

const navItems = [
  { name: '翻译练习', path: '/practice' },
  { name: '定级测试', path: '/level-test' },
  { name: '我的记录', path: '/history' }
]

const handleCommand = async (command) => {
  switch (command) {
    case 'profile':
      router.push('/profile')
      break
    case 'stats':
      router.push('/stats')
      break
    case 'logout':
      await userStore.logout()
      router.push('/login')
      break
  }
}
</script>
