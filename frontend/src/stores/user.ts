import { defineStore } from 'pinia'
import axios from 'axios'
import Cookies from 'js-cookie'

axios.defaults.baseURL = import.meta.env.VITE_API_BASE_URL || ''

// 请求拦截器：添加 JWT token
axios.interceptors.request.use(
  (config: any) => { // 新增 : any 类型
    const token = Cookies.get('token')
    if (token) {
      config.headers.Authorization = `Bearer ${token}`
    }
    return config
  },
  (error: any) => Promise.reject(error) // 新增 : any 类型
)

export const useUserStore = defineStore('user', {
  state: () => ({
    token: Cookies.get('token') || '',
    userInfo: {} as { id: number; username: string; email?: string }
  }),
  actions: {
    async login(data: { username: string; password: string }) {
      const formData = new URLSearchParams()
      formData.append('username', data.username)
      formData.append('password', data.password)
      formData.append('grant_type', 'password')

      try {
        const res = await axios.post('/api/user/login', formData, {
          headers: {
            'Content-Type': 'application/x-www-form-urlencoded'
          }
        })
        this.token = res.data.token || res.data.access_token
        this.userInfo = res.data.user || { id: 0, username: data.username }
        Cookies.set('token', this.token, { expires: 7 })
        localStorage.setItem('token', this.token)
        localStorage.setItem('user', JSON.stringify(this.userInfo))
        return res.data
      } catch (err: any) {
        // 打印所有错误细节
        console.log('登录接口错误：', {
          status: err.response?.status,
          data: err.response?.data,
          message: err.message
        })
        // 抛出自定义错误，前端能直接拿到
        throw new Error(
          err.response?.data?.detail || 
          `登录失败（状态码：${err.response?.status}）` || 
          '登录失败'
        )
      }
    },

    async register(data: { username: string; password: string; email?: string }) {
      try {
        const res = await axios.post('/api/user/register', data)
        return res.data
      } catch (err: any) {
        console.log('注册接口错误：', {
          status: err.response?.status,
          data: err.response?.data,
          message: err.message
        })
        // 直接提取后端返回的 detail
        const errMsg = err.response?.data?.detail || '注册失败'
        throw new Error(errMsg)
      }
    },

    logout() {
      this.token = ''
      this.userInfo = {} as any
      Cookies.remove('token')
      localStorage.removeItem('token')
      localStorage.removeItem('user')
    }
  }
})