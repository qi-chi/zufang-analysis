<template>
  <div class="login-page">
    <div class="login-card">
      <h2 class="login-title">用户登录</h2>
      <form class="login-form" @submit.prevent="onLogin">
        <div class="form-item">
          <label class="form-label">用户名</label>
          <input
            type="text"
            class="form-input"
            v-model="form.username"
            placeholder="请输入用户名"
            required
          />
        </div>
        <div class="form-item">
          <label class="form-label">密码</label>
          <input
            type="password"
            class="form-input"
            v-model="form.password"
            placeholder="请输入密码"
            required
          />
        </div>
        <button type="submit" class="form-btn" :disabled="loading">
          {{ loading ? '登录中...' : '登录' }}
        </button>
        <div class="form-tip">
          还没有账号？<a @click="$router.push('/register')">立即注册</a>
        </div>
      </form>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import { useUserStore } from '@/stores/user'
import { useRouter } from 'vue-router'
import Cookies from 'js-cookie'

const userStore = useUserStore()
const router = useRouter()
const loading = ref(false)
const form = ref({
  username: '',
  password: ''
})

const onLogin = async () => {
  if (!form.value.username || !form.value.password) {
    alert('请输入用户名和密码')
    return
  }
  loading.value = true
  try {
    // 方案1：直接调用 userStore.login 方法（推荐，复用已有逻辑，避免冗余）
    const data = await userStore.login(form.value)
    
    // 方案2：如果要自己写请求，注释上面一行，取消下面注释（二选一）
    // const formData = new URLSearchParams()
    // formData.append('username', form.value.username)
    // formData.append('password', form.value.password)
    // formData.append('grant_type', 'password')
    // const response = await fetch('http://localhost:8000/api/user/login', {
    //   method: 'POST',
    //   headers: {
    //     'Content-Type': 'application/x-www-form-urlencoded'
    //   },
    //   body: formData
    // })
    // if (!response.ok) {
    //   const errData = await response.json()
    //   throw new Error(errData.detail || '登录失败')
    // }
    // const data = await response.json()

    // ✅ 核心修复：删除重复的 localStorage 赋值（userStore.login 内部已处理）
    // 只保留这行即可（如果用方案2，才需要下面的赋值）
    // userStore.token = data.access_token || data.token
    // userStore.userInfo = { id: 0, username: form.value.username, email: '' }
    // Cookies.set('token', userStore.token, { expires: 7 })

    alert('登录成功')
    router.push('/')
  } catch (err: any) {
    alert(err.message || '登录失败，请检查账号密码')
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.login-page {
  min-height: 80vh;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 20px;
}
.login-card {
  width: 100%;
  max-width: 400px;
  border: 1px solid var(--border);
  background: var(--card);
  border-radius: 24px;
  padding: 36px;
  box-shadow: var(--shadow);
}
.login-title {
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
}
.form-btn:disabled {
  filter: grayscale(0.5);
  cursor: not-allowed;
}
.form-tip {
  text-align: center;
  font-size: 14px;
  color: var(--muted);
  margin-top: 16px;
}
.form-tip a {
  color: var(--accent);
  text-decoration: none;
  cursor: pointer;
}

:root {
  --border: #d1d5db;
  --card: #ffffff;
  --shadow: 0 2px 8px rgba(0,0,0,0.08);
  --muted: #6b7280;
  --accent: #f59e0b;
}
</style>