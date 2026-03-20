<template>
  <div class="app-container">
    <!-- 顶部导航：只保留登录/注册按钮，删除标题区域 -->
    <div class="top-nav">
      <div class="header-container"></div>
      <div class="auth-buttons">
        <button class="auth-btn" @click="showLoginModal = true" v-if="!userStore.token">
          登录
        </button>
        <button class="auth-btn" @click="showRegisterModal = true" v-if="!userStore.token">
          注册
        </button>
        <div class="user-info" v-else>
          <span class="username">{{ userStore.userInfo.username }}</span>
          <button class="auth-btn logout-btn" @click="userStore.logout">
            退出
          </button>
        </div>
      </div>
    </div>

    <!-- 路由出口：原有页面内容会渲染在这里（AppView.vue） -->
    <router-view />

    <!-- 登录弹窗 -->
    <div v-if="showLoginModal" class="modal-overlay" @click.self="closeModals">
      <div class="modal-content">
        <h3 class="modal-title">用户登录</h3>
        <div class="form-item">
          <label>用户名</label>
          <input v-model="loginForm.username" placeholder="请输入用户名" />
        </div>
        <div class="form-item">
          <label>密码</label>
          <input type="password" v-model="loginForm.password" placeholder="请输入密码" />
        </div>
        <button class="modal-btn" @click="handleLogin" :disabled="loading">
          {{ loading ? '登录中...' : '登录' }}
        </button>
        <p class="modal-tip">
          还没有账号？
          <span class="link" @click="showRegisterModal = true; showLoginModal = false">立即注册</span>
        </p>
        <button class="modal-close" @click="closeModals">关闭</button>
      </div>
    </div>

    <!-- 注册弹窗 -->
    <div v-if="showRegisterModal" class="modal-overlay" @click.self="closeModals">
      <div class="modal-content">
        <h3 class="modal-title">用户注册</h3>
        <div class="form-item">
          <label>用户名</label>
          <input v-model="registerForm.username" placeholder="请输入用户名" />
        </div>
        <div class="form-item">
          <label>密码</label>
          <input type="password" v-model="registerForm.password" placeholder="请输入密码" />
        </div>
        <div class="form-item">
          <label>邮箱</label>
          <input v-model="registerForm.email" placeholder="请输入邮箱" />
        </div>
        <button class="modal-btn" @click="handleRegister" :disabled="loading">
          {{ loading ? '注册中...' : '注册' }}
        </button>
        <p class="modal-tip">
          已有账号？
          <span class="link" @click="showLoginModal = true; showRegisterModal = false">去登录</span>
        </p>
        <button class="modal-close" @click="closeModals">关闭</button>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, provide } from 'vue'
import { useUserStore } from '@/stores/user'

const userStore = useUserStore()
const showLoginModal = ref(false)
const showRegisterModal = ref(false)
const loading = ref(false)
const loginForm = ref({ username: '', password: '' })
const registerForm = ref({ username: '', password: '', email: '' })

// ========== 核心新增：导出打开登录弹窗的方法 ==========
provide('openLoginModal', () => {
  showLoginModal.value = true
})

const closeModals = () => {
  showLoginModal.value = false
  showRegisterModal.value = false
  loginForm.value = { username: '', password: '' }
  registerForm.value = { username: '', password: '', email: '' }
}

const handleLogin = async () => {
  if (!loginForm.value.username || !loginForm.value.password) {
    alert('请输入用户名和密码')
    return
  }
  loading.value = true
  try {
    await userStore.login(loginForm.value)
    alert('登录成功')
    closeModals()
  } catch (err: any) {
    alert(err.response?.data?.detail || '登录失败')
  } finally {
    loading.value = false
  }
}

const handleRegister = async () => {
  if (!registerForm.value.username || !registerForm.value.password) {
    alert('请输入用户名和密码')
    return
  }
  loading.value = true
  try {
    await userStore.register(registerForm.value)
    alert('注册成功，请登录')
    showLoginModal.value = true
    showRegisterModal.value = false
  } catch (err: any) {
    alert(err.response?.data?.detail || '注册失败')
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
/* 顶部导航布局：弹性布局，按钮靠右 */
.top-nav {
  display: flex;
  justify-content: space-between;
  align-items: center;
  max-width: 1200px;
  margin: 0 auto;
  padding: 0 16px;
  margin-bottom: 14px;
}
.header-container {
  flex: 1;
}
.auth-buttons {
  display: flex;
  gap: 12px;
  align-items: center;
}
.auth-btn {
  height: 36px;
  padding: 0 16px;
  border-radius: 12px;
  border: 1px solid rgba(245, 158, 11, 0.55);
  background: linear-gradient(135deg, rgba(245, 158, 11, 0.9), rgba(251, 113, 133, 0.75));
  color: #1f2937;
  font-weight: 750;
  cursor: pointer;
  transition: all 0.2s ease;
}
.auth-btn:hover {
  filter: brightness(1.05);
}
.logout-btn {
  background: linear-gradient(135deg, rgba(245, 158, 11, 0.7), rgba(251, 113, 133, 0.55));
}
.user-info {
  display: flex;
  gap: 12px;
  align-items: center;
  color: #b45309;
  font-weight: 600;
}
.app-container {
  max-width: 1200px;
  margin: 0 auto;
  padding: 16px;
}

/* 弹窗样式 */
.modal-overlay {
  position: fixed;
  top: 0; left: 0; right: 0; bottom: 0;
  background: rgba(0,0,0,0.5);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 1000;
}
.modal-content {
  background: white;
  padding: 24px;
  border-radius: 16px;
  min-width: 320px;
  max-width: 400px;
}
.modal-title {
  text-align: center;
  font-size: 20px;
  font-weight: 700;
  color: #b45309;
  margin-bottom: 20px;
}
.form-item {
  margin-bottom: 16px;
}
.form-item label {
  display: block;
  font-size: 14px;
  color: #6b7280;
  margin-bottom: 8px;
}
.form-item input {
  width: 100%;
  height: 40px;
  border-radius: 8px;
  border: 1px solid #d1d5db;
  padding: 0 12px;
  font-size: 14px;
}
.modal-btn {
  width: 100%;
  height: 40px;
  border-radius: 8px;
  border: none;
  background: linear-gradient(135deg, #f59e0b, #fb7185);
  color: white;
  font-weight: 600;
  cursor: pointer;
  margin-bottom: 12px;
}
.modal-btn:disabled {
  opacity: 0.7;
  cursor: not-allowed;
}
.modal-tip {
  text-align: center;
  font-size: 14px;
  color: #6b7280;
}
.link {
  color: #3b82f6;
  cursor: pointer;
  text-decoration: underline;
}
.modal-close {
  width: 100%;
  height: 36px;
  border-radius: 8px;
  border: 1px solid #d1d5db;
  background: white;
  color: #6b7280;
  cursor: pointer;
  margin-top: 8px;
}
</style>