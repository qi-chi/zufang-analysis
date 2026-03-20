/// <reference types="vite/client" />
declare module '*.vue' {
  import type { DefineComponent } from 'vue'
  const component: DefineComponent<{}, {}, any>
  export default component
}

// 解决第三方包类型报错（可选）
declare module 'js-cookie'
declare module 'axios'