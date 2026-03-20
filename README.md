# 武汉租房数据分析系统

基于58同城租房数据的聚类分析与智能推荐系统。

## 项目简介

本项目通过爬取58同城武汉租房数据，进行数据清洗、特征工程、K-Means聚类分析，并实现智能房源推荐功能。

## 功能特性

- 📊 **数据可视化**：房源分布热力图、聚类饼图
- 🏠 **房源推荐**：基于用户需求的智能房源推荐
- 🔍 **自然语言搜索**：支持自然语言描述找房需求
- 💰 **价格评估**：随机森林模型预测合理租金
- 👤 **用户系统**：用户注册、登录、Token认证

## 技术栈

### 后端

- Python 3.10+
- FastAPI
- SQLAlchemy
- MySQL
- Scikit-learn

### 前端

- Vue 3
- TypeScript
- Vite

## 项目结构

```
zufang-analysis-final/
├── backend/                 # 后端代码
│   ├── main.py             # FastAPI 入口
│   ├── auth.py             # 用户认证
│   ├── database.py         # 数据库连接
│   ├── models.py           # 数据模型
│   └── landmarks.py        # 地标处理
├── frontend/               # 前端代码
│   ├── src/                # 源码
│   └── dist/               # 打包文件
├── app.py                  # Streamlit 可视化界面
├── 58_spider.py            # 爬虫脚本
├── data_cleaning.py        # 数据清洗
├── feature_engineering.py  # 特征工程
├── kmeans_clustering.py    # 聚类分析
└── price_model.py          # 价格预测模型
```

## 快速开始

### 前端运行

```bash
cd frontend
npm install
npm run dev
```

### 后端运行

```bash
cd backend
pip install -r requirements.txt
uvicorn main:app --reload
```

### Streamlit 界面

```bash
streamlit run app.py
```

## 数据库配置

修改 `backend/database.py` 中的数据库配置：

```python
MYSQL_CONFIG = {
    "host": "localhost",
    "port": 3306,
    "user": "your_username",
    "password": "your_password",
    "database": "spider_db",
    "charset": "utf8mb4"
}
```

## 环境变量

创建 `backend/.env` 文件：

```env
LLM_BASE_URL=https://open.bigmodel.cn/api/paas/v4
LLM_API_KEY=your_api_key
LLM_MODEL=glm-4-flash
```

## License

MIT
