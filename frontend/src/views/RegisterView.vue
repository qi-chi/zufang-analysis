<template>
  <div class="register-page">
    <div class="register-card">
      <h2 class="register-title">用户注册</h2>
      <form class="register-form" @submit.prevent="onRegister">
        <div class="form-item">
          <label class="form-label">用户名</label>
          <input
            type="text"
            class="form-input"
            v-model="form.username"
            placeholder="请输入用户名（3-16位）"
            required
          />
        </div>
        <div class="form-item">
          <label class="form-label">密码</label>
          <input
            type="password"
            class="form-input"
            v-model="form.password"
            placeholder="请输入密码（6位以上）"
            required
          />
        </div>
        <div class="form-item">
          <label class="form-label">邮箱（选填）</label>
          <input
            type="email"
            class="form-input"
            v-model="form.email"
            placeholder="请输入邮箱"
          />
        </div>
        <button type="submit" class="form-btn" :disabled="loading">
          {{ loading ? '注册中...' : '注册' }}
        </button>
        <div class="form-tip">
          已有账号？<a @click="$router.push('/login')">立即登录</a>
        </div>
      </form>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import { useUserStore } from '@/stores/user'
import { useRouter } from 'vue-router'

const userStore = useUserStore()
const router = useRouter()
const loading = ref(false)
const form = ref({
  username: '',
  password: '',
  email: ''
})

// 注册方法
const onRegister = async () => {
  if (!form.value.username || form.value.username.length < 3) {
    alert('用户名需3-16位')
    return
  }
  if (!form.value.password || form.value.password.length < 6) {
    alert('密码需6位以上')
    return
  }
  loading.value = true
  try {
    await userStore.register(form.value)
    alert('注册成功，请登录')
    router.push('/login') // 跳转到登录页
  } catch (err: any) {
    alert(err.response?.data?.detail || '注册失败，用户名已存在')
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
/* 与登录页样式一致，直接复用，仅修改类名 */
.register-page {
  min-height: 80vh;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 20px;
}
.register-card {
  width: 100%;
  max-width: 400px;
  border: 1px solid var(--border);
  background: var(--card);
  border-radius: 24px;
  padding: 36px;
  box-shadow: var(--shadow);
}
.register-title {
  text-align: center;
  font-size: 24px;
  font-weight: 900;
  color: #b45309;
  margin-bottom: 24px;
}
.form-item {
  margin-bottom: 20px;
}
.form-label {
  display: block;
  font-size: 14px;
  color: var(--muted);
  margin-bottom: 8px;
}
.form-input {
  width: 100%;
  height: 44px;
  border-radius: 12px;
  border: 1px solid var(--border);
  background: rgba(255, 255, 255, 0.9);
  padding: 0 16px;
  outline: none;
  font-size: 16px;
}
.form-input:focus {
  border-color: var(--accent);
}
.form-btn {
  width: 100%;
  height: 44px;
  border-radius: 12px;
  border: 1px solid rgba(245, 158, 11, 0.55);
  background: linear-gradient(135deg, rgba(245, 158, 11, 0.9), rgba(251, 113, 133, 0.75));
  color: #1f2937;
  font-weight: 750;
  cursor: pointer;
  font-size: 16px;
  margin-bottom: 16px;
}
.form-btn:disabled {
  filter: grayscale(0.5);
  cursor: not-allowed;
}
.form-tip {
  text-align: center;
  font-size: 14px;
  color: var(--muted);
}
.form-tip a {
  color: var(--accent);
  text-decoration: none;
  cursor: pointer;
}
</style>