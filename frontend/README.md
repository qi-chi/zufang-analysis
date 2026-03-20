## Vue 前端（温馨风格）

这个前端**不依赖后端**，直接从 `public/data/zufang_data_clustered.csv` 读取数据，提供：

- 顶部：项目名称 + 简短说明
- 输入区：预算范围（两个输入框）+ 区位搜索 + 区位下拉 + “开始推荐”
- 展示区：左右两列（桌面端）
  - 左：推荐房源列表（卡片式、可滚动）
  - 右：区域租金“热力图”（以条形+颜色表达平均租金热度）

### 启动

进入 `frontend/` 后执行：

```bash
npm install
npm run dev
```

浏览器打开终端提示的地址即可。

### 替换成你自己的数据

把根目录生成的 `zufang_data_clustered.csv` 覆盖到：

`frontend/public/data/zufang_data_clustered.csv`

