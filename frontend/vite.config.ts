import { defineConfig } from "vite";
import vue from "@vitejs/plugin-vue";
import { resolve } from "path"; // 新增：路径解析

export default defineConfig({
  plugins: [vue()],
  server: {
    port: 5173,
    proxy: {
      "/api": {
        target: "http://127.0.0.1:8000",
        changeOrigin: true,
      },
      "/health": {
        target: "http://127.0.0.1:8000",
        changeOrigin: true,
      },
    },
  },
  // 新增：配置路径别名 @ 指向 src 目录，解决路径报错
  resolve: {
    alias: {
      "@": resolve(__dirname, "src"),
    },
  },
});