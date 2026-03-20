import { createRouter, createWebHistory } from 'vue-router'
import { useUserStore } from '@/stores/user'
// 确保以下组件路径和你的文件一致
import AppView from '@/views/AppView.vue'
import LoginView from '@/views/LoginView.vue'
import RegisterView from '@/views/RegisterView.vue'

const router = createRouter({
  history: createWebHistory(),
  routes: [
    { path: '/', name: 'home', component: AppView },
    { path: '/login', name: 'login', component: LoginView },
    { path: '/register', name: 'register', component: RegisterView },
    { path: '/:pathMatch(.*)*', redirect: '/' } // 404 重定向
  ]
})

// 路由守卫：未登录拦截需权限的页面
router.beforeEach((to, from, next) => {
  const userStore = useUserStore()
  const requireAuth = to.meta?.requireAuth ?? false
  if (requireAuth && !userStore.token) {
    next({ name: 'login' })
  } else {
    next()
  }
})

export default router