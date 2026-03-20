import { createApp } from "vue";
import { createPinia } from 'pinia' // 新增：Pinia 状态管理
import router from './router' // 新增：路由
import App from "./App.vue";
import "./styles.css";

// 初始化 App
const app = createApp(App)
// 注册 Pinia 和 路由
app.use(createPinia())
app.use(router)
// 挂载到 DOM
app.mount("#app");