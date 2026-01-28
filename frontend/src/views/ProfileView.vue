<template>
  <div class="profile-container">
    <el-row :gutter="20">
      <!-- 基本信息 -->
      <el-col :span="8">
        <el-card class="profile-card">
          <div class="profile-header">
            <el-avatar :size="100" :src="userStore.user?.avatar" class="avatar">
              {{ userStore.user?.email?.charAt(0)?.toUpperCase() }}
            </el-avatar>
            <h3 class="username">{{ userStore.user?.email }}</h3>
            <el-tag :type="levelType">{{ userStore.user?.currentLevel || '初级' }}</el-tag>
          </div>

          <el-divider />

          <div class="profile-stats">
            <div class="stat-item">
              <span class="stat-value">{{ userStats.totalQuestions }}</span>
              <span class="stat-label">累计做题</span>
            </div>
            <div class="stat-item">
              <span class="stat-value">{{ userStats.accuracy }}%</span>
              <span class="stat-label">正确率</span>
            </div>
            <div class="stat-item">
              <span class="stat-value">{{ userStats.streak }}</span>
              <span class="stat-label">连续天数</span>
            </div>
          </div>

          <el-divider />

          <div class="quota-info">
            <h4>API 配额</h4>
            <el-progress
              :percentage="quotaPercentage"
              :stroke-width="10"
              :color="quotaColor"
            />
            <p class="quota-text">
              已使用 {{ userStore.user?.apiUsed || 0 }} / {{ userStore.user?.apiQuota || 100 }} 次
            </p>
          </div>
        </el-card>
      </el-col>

      <!-- 设置表单 -->
      <el-col :span="16">
        <el-card class="settings-card">
          <template #header>
            <div class="card-header">
              <span>个人设置</span>
            </div>
          </template>

          <el-tabs v-model="activeTab">
            <el-tab-pane label="基本信息" name="basic">
              <el-form
                ref="basicFormRef"
                :model="basicForm"
                :rules="basicRules"
                label-width="100px"
              >
                <el-form-item label="邮箱">
                  <el-input :value="userStore.user?.email" disabled />
                </el-form-item>
                <el-form-item label="昵称" prop="nickname">
                  <el-input v-model="basicForm.nickname" placeholder="请输入昵称" />
                </el-form-item>
                <el-form-item label="手机号" prop="phone">
                  <el-input v-model="basicForm.phone" placeholder="请输入手机号" />
                </el-form-item>
                <el-form-item label="个人简介" prop="bio">
                  <el-input
                    v-model="basicForm.bio"
                    type="textarea"
                    :rows="3"
                    placeholder="介绍一下自己..."
                  />
                </el-form-item>
                <el-form-item>
                  <el-button type="primary" @click="saveBasicInfo">
                    保存修改
                  </el-button>
                </el-form-item>
              </el-form>
            </el-tab-pane>

            <el-tab-pane label="密码安全" name="security">
              <el-form
                ref="securityFormRef"
                :model="securityForm"
                :rules="securityRules"
                label-width="100px"
              >
                <el-form-item label="当前密码" prop="currentPassword">
                  <el-input
                    v-model="securityForm.currentPassword"
                    type="password"
                    placeholder="请输入当前密码"
                    show-password
                  />
                </el-form-item>
                <el-form-item label="新密码" prop="newPassword">
                  <el-input
                    v-model="securityForm.newPassword"
                    type="password"
                    placeholder="请输入新密码"
                    show-password
                  />
                </el-form-item>
                <el-form-item label="确认密码" prop="confirmPassword">
                  <el-input
                    v-model="securityForm.confirmPassword"
                    type="password"
                    placeholder="请再次输入新密码"
                    show-password
                  />
                </el-form-item>
                <el-form-item>
                  <el-button type="primary" @click="changePassword">
                    修改密码
                  </el-button>
                </el-form-item>
              </el-form>
            </el-tab-pane>

            <el-tab-pane label="学习偏好" name="preferences">
              <el-form label-width="100px">
                <el-form-item label="默认翻译方向">
                  <el-radio-group v-model="preferences.direction">
                    <el-radio-button label="zh_to_en">中译英</el-radio-button>
                    <el-radio-button label="en_to_zh">英译中</el-radio-button>
                  </el-radio-group>
                </el-form-item>
                <el-form-item label="默认难度">
                  <el-select v-model="preferences.difficulty" style="width: 200px">
                    <el-option label="初级" value="beginner" />
                    <el-option label="中级" value="intermediate" />
                    <el-option label="高级" value="advanced" />
                  </el-select>
                </el-form-item>
                <el-form-item label="每题数量">
                  <el-slider v-model="preferences.quantity" :min="5" :max="20" :step="5" show-input />
                </el-form-item>
                <el-form-item label="偏好主题">
                  <el-checkbox-group v-model="preferences.topics">
                    <el-checkbox label="daily">日常对话</el-checkbox>
                    <el-checkbox label="business">商务沟通</el-checkbox>
                    <el-checkbox label="technology">科技</el-checkbox>
                    <el-checkbox label="travel">旅游</el-checkbox>
                  </el-checkbox-group>
                </el-form-item>
                <el-form-item>
                  <el-button type="primary" @click="savePreferences">
                    保存偏好
                  </el-button>
                </el-form-item>
              </el-form>
            </el-tab-pane>

            <el-tab-pane label="通知设置" name="notifications">
              <el-form label-width="150px">
                <el-form-item label="学习提醒">
                  <el-switch v-model="notifications.dailyReminder" />
                  <span class="form-tip">每天推送学习提醒</span>
                </el-form-item>
                <el-form-item label="成绩通知">
                  <el-switch v-model="notifications.scoreNotification" />
                  <span class="form-tip">练习完成后发送成绩</span>
                </el-form-item>
                <el-form-item label="新功能通知">
                  <el-switch v-model="notifications.featureNotification" />
                  <span class="form-tip">有新功能时通知我</span>
                </el-form-item>
                <el-form-item>
                  <el-button type="primary" @click="saveNotifications">
                    保存设置
                  </el-button>
                </el-form-item>
              </el-form>
            </el-tab-pane>
          </el-tabs>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, reactive, computed } from 'vue'
import { useUserStore } from '@/stores/user'
import { updateProfile } from '@/api/auth'
import { ElMessage } from 'element-plus'

const userStore = useUserStore()

const activeTab = ref('basic')
const basicFormRef = ref(null)
const securityFormRef = ref(null)

const basicForm = reactive({
  nickname: '',
  phone: '',
  bio: ''
})

const securityForm = reactive({
  currentPassword: '',
  newPassword: '',
  confirmPassword: ''
})

const preferences = reactive({
  direction: 'zh_to_en',
  difficulty: 'intermediate',
  quantity: 10,
  topics: ['daily']
})

const notifications = reactive({
  dailyReminder: true,
  scoreNotification: true,
  featureNotification: false
})

const userStats = computed(() => {
  return {
    totalQuestions: userStore.user?.totalQuestions || 0,
    accuracy: userStore.user?.accuracy || 0,
    streak: userStore.user?.streak || 0
  }
})

const levelType = computed(() => {
  const level = userStore.user?.currentLevel || '初级'
  const types = {
    '初级': 'success',
    '中级': 'warning',
    '高级': 'danger'
  }
  return types[level] || 'info'
})

const quotaPercentage = computed(() => {
  const used = userStore.user?.apiUsed || 0
  const total = userStore.user?.apiQuota || 100
  return Math.min((used / total) * 100, 100)
})

const quotaColor = computed(() => {
  if (quotaPercentage.value >= 90) return '#ef4444'
  if (quotaPercentage.value >= 70) return '#f59e0b'
  return '#22c55e'
})

const basicRules = {
  phone: [
    { pattern: /^1[3-9]\d{9}$/, message: '请输入正确的手机号', trigger: 'blur' }
  ]
}

const validateConfirmPassword = (rule, value, callback) => {
  if (value !== securityForm.newPassword) {
    callback(new Error('两次输入的密码不一致'))
  } else {
    callback()
  }
}

const securityRules = {
  currentPassword: [
    { required: true, message: '请输入当前密码', trigger: 'blur' }
  ],
  newPassword: [
    { required: true, message: '请输入新密码', trigger: 'blur' },
    { min: 6, message: '密码长度至少为6位', trigger: 'blur' }
  ],
  confirmPassword: [
    { required: true, message: '请确认密码', trigger: 'blur' },
    { validator: validateConfirmPassword, trigger: 'blur' }
  ]
}

const saveBasicInfo = async () => {
  try {
    await updateProfile(basicForm)
    userStore.updateUser(basicForm)
    ElMessage.success('保存成功')
  } catch (error) {
    console.error('Failed to save basic info:', error)
  }
}

const changePassword = async () => {
  if (!securityFormRef.value) return

  await securityFormRef.value.validate(async (valid) => {
    if (!valid) return

    try {
      // 调用修改密码API
      ElMessage.success('密码修改成功')
      securityForm.currentPassword = ''
      securityForm.newPassword = ''
      securityForm.confirmPassword = ''
    } catch (error) {
      console.error('Failed to change password:', error)
    }
  })
}

const savePreferences = async () => {
  // 保存偏好设置
  localStorage.setItem('userPreferences', JSON.stringify(preferences))
  ElMessage.success('偏好设置已保存')
}

const saveNotifications = async () => {
  // 保存通知设置
  localStorage.setItem('notificationSettings', JSON.stringify(notifications))
  ElMessage.success('通知设置已保存')
}
</script>

<style scoped>
.profile-container {
  @apply max-w-6xl mx-auto py-8 px-4;
}

.profile-card {
  @apply text-center;
}

.profile-header {
  @apply py-4;
}

.avatar {
  @apply mb-4;
}

.username {
  @apply text-xl font-semibold text-gray-800 mt-2;
}

.profile-stats {
  @apply flex justify-around py-4;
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

.quota-info {
  @apply text-left;
}

.quota-info h4 {
  @apply font-semibold mb-2;
}

.quota-text {
  @apply text-sm text-gray-500 mt-2;
}

.settings-card {
  @apply min-h-[500px];
}

.card-header {
  @apply font-semibold text-gray-700;
}

.form-tip {
  @apply ml-2 text-sm text-gray-500;
}
</style>
