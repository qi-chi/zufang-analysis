# -*- coding: utf-8 -*-
import streamlit as st
import pandas as pd
from PIL import Image

# ================= 核心：聚类名称映射（从数据文件动态获取）=================
# 分类命名规则：价格档次 + 面积档次 + 主力户型
# 价格档次：经济(<中位85%) / 中档(85%-115%) / 舒适(115%-150%) / 高端(>150%)
# 面积档次：紧凑(<45㎡) / 标准(45-70㎡) / 宽敞(70-100㎡) / 大平层(>100㎡)
# 例如："经济紧凑1室"、"舒适宽敞2室"、"高端大平层3室"
cluster_names = {
    0: "经济紧凑1室",
    1: "舒适大平层2室", 
    2: "中档标准1室",
    3: "经济标准1室",
    4: "中档宽敞2室"
}

# 页面配置
st.set_page_config(
    page_title="58同城租房数据聚类分析系统",
    page_icon="🏠",
    layout="wide"
)

# ================= 加载数据（优化：读取cluster_name列）=================
@st.cache_data
def load_data():
    df_clean = pd.read_csv("zufang_data_clean.csv", encoding="utf-8-sig")
    df_clustered = pd.read_csv("zufang_data_clustered.csv", encoding="utf-8-sig")
    cluster_analysis = pd.read_csv("cluster_analysis.csv", encoding="utf-8-sig", index_col=0)
    
    # 字段名美化
    df_clean.rename(columns={
        "total_price": "租金（元/月）",
        "unit_price": "单价（元/㎡）",
        "square": "面积（㎡）",
        "size": "户型",
        "district": "区域（武汉）"
    }, inplace=True)
    
    # 核心优化：给df_clustered添加聚类名称列（兼容旧数据）
    if "cluster_name" not in df_clustered.columns:
        df_clustered["cluster_name"] = df_clustered["cluster_label"].map(cluster_names)
    
    # 美化df_clustered的字段名
    df_clustered.rename(columns={
        "total_price": "租金（元/月）",
        "unit_price": "单价（元/㎡）",
        "square": "面积（㎡）",
        "size": "户型",
        "district": "区域（武汉）",
        "cluster_name": "房源类型"
    }, inplace=True)
    
    return df_clean, df_clustered, cluster_analysis

# 全局加载变量
df_clean, df_clustered, cluster_analysis = load_data()

# ================= 侧边栏导航 =================
st.sidebar.title("🏠 租房数据分析")
page = st.sidebar.radio(
    "请选择功能模块：",
    ["📊 数据概览", "📈 聚类结果可视化", "🔍 房源推荐", "📝 项目说明"]
)

# ================= 模块1：数据概览（保持不变，已优化）=================
if page == "📊 数据概览":
    st.title("📊 租房数据集概览")
    
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("总房源数量", f"{len(df_clean)} 套")
    with col2:
        st.metric("平均租金", f"{df_clean['租金（元/月）'].mean():.2f} 元/月")
    with col3:
        st.metric("平均面积", f"{df_clean['面积（㎡）'].mean():.2f} ㎡")
    
    st.subheader("🔍 数据预览（前10条）")
    st.dataframe(
        df_clean[["区域（武汉）", "租金（元/月）", "面积（㎡）", "户型"]].head(10),
        use_container_width=True,
        hide_index=False,
        column_config={
            "区域（武汉）": st.column_config.TextColumn(label="区域", width="medium"),
            "租金（元/月）": st.column_config.NumberColumn(label="租金（元/月）", format="%.2f"),
            "面积（㎡）": st.column_config.NumberColumn(label="面积（㎡）", format="%.2f"),
            "户型": st.column_config.TextColumn(label="户型", width="small")
        }
    )

# ================= 模块2：聚类结果可视化（核心优化：全量替换为业务名称）=================
elif page == "📈 聚类结果可视化":
    st.title("📈 K-Means 聚类结果可视化")
    
    tab1, tab2, tab3 = st.tabs(["房源类型分布", "价格-面积散点图", "区域单价热力图"])
    
    with tab1:
        st.subheader("各类型房源数量占比")
        # 兼容新旧饼图文件
        try:
            pie_img = Image.open("cluster_pie.png")
            st.image(pie_img, use_column_width=True)
        except:
            st.warning("暂无房源类型分布饼图，请先运行kmeans_clustering.py生成")
    
    with tab2:
        st.subheader("房源价格-面积类型分布")
        try:
            scatter_img = Image.open("cluster_scatter.png")
            st.image(scatter_img, use_column_width=True)
        except:
            st.warning("暂无价格-面积散点图，请先运行visualization.py生成")
    
    with tab3:
        st.subheader("区域-类型单价热力图")
        try:
            heatmap_img = Image.open("district_price_heatmap.png")
            st.image(heatmap_img, use_column_width=True)
        except:
            st.warning("暂无区域单价热力图，请先运行advanced_visualization.py生成")
    
    st.subheader("📝 各类型房源核心特征")
    # 优化：如果cluster_analysis的索引是数字，先替换为业务名称
    if all(isinstance(idx, (int, float)) for idx in cluster_analysis.index):
        cluster_analysis_renamed = cluster_analysis.rename(index=cluster_names)
    else:
        cluster_analysis_renamed = cluster_analysis  # 已用新名称
    
    st.dataframe(
        cluster_analysis_renamed,
        use_container_width=True,
        hide_index=False,  # 显示房源类型名称
        column_config={
            "total_price": st.column_config.NumberColumn(label="平均租金（元/月）", format="%.2f"),
            "unit_price": st.column_config.NumberColumn(label="平均单价（元/㎡）", format="%.2f"),
            "square": st.column_config.NumberColumn(label="平均面积（㎡）", format="%.2f"),
            "elevator": st.column_config.NumberColumn(label="电梯占比", format="%.2f"),
            "size": st.column_config.TextColumn(label="主力户型"),
            "district": st.column_config.TextColumn(label="主力区域")
        }
    )

# ================= 模块3：房源推荐（核心优化：用业务名称展示+筛选）=================
elif page == "🔍 房源推荐":
    st.title("🔍 基于房源类型的智能推荐")
    
    # 侧边栏新增：房源类型筛选
    st.sidebar.subheader("💡 请输入你的需求：")
    house_type = st.sidebar.selectbox(
        "选择房源类型",
        options=["全部"] + list(cluster_names.values())
    )
    price_max = st.sidebar.slider(
        "租金上限（元/月）",
        min_value=int(df_clustered["租金（元/月）"].min()),
        max_value=int(df_clustered["租金（元/月）"].max()),
        value=int(df_clustered["租金（元/月）"].quantile(0.75))
    )
    area_min = st.sidebar.slider(
        "面积下限（㎡）",
        min_value=int(df_clustered["面积（㎡）"].min()),
        max_value=int(df_clustered["面积（㎡）"].max()),
        value=int(df_clustered["面积（㎡）"].quantile(0.25))
    )
    district = st.sidebar.selectbox(
        "选择区域",
        options=["全部"] + df_clustered["区域（武汉）"].unique().tolist()
    )
    
    def recommend_houses(house_type, price_max, area_min, district):
        # 基础筛选条件
        filter_condition = (
            (df_clustered["租金（元/月）"] <= price_max) &
            (df_clustered["面积（㎡）"] >= area_min)
        )
        # 房源类型筛选
        if house_type != "全部":
            filter_condition &= (df_clustered["房源类型"] == house_type)
        # 区域筛选
        if district != "全部":
            filter_condition &= df_clustered["区域（武汉）"].str.contains(district, na=False)
        
        filtered = df_clustered[filter_condition]
        if len(filtered) == 0:
            st.warning("⚠️ 暂无匹配房源，为你推荐热门房源类型")
            top_type = df_clustered["房源类型"].value_counts().index[0]
            return df_clustered[df_clustered["房源类型"] == top_type].head(5)
        
        return filtered.head(5)
    
    if st.button("🚀 开始推荐房源"):
        recommended = recommend_houses(house_type, price_max, area_min, district)
        st.success("✅ 为你推荐以下房源：")
        st.dataframe(
            recommended[["区域（武汉）", "租金（元/月）", "面积（㎡）", "户型", "房源类型"]],
            use_container_width=True,
            hide_index=False,
            column_config={
                "区域（武汉）": st.column_config.TextColumn(label="区域", width="medium"),
                "租金（元/月）": st.column_config.NumberColumn(label="租金（元/月）", format="%.2f"),
                "面积（㎡）": st.column_config.NumberColumn(label="面积（㎡）", format="%.2f"),
                "户型": st.column_config.TextColumn(label="户型", width="small"),
                "房源类型": st.column_config.TextColumn(label="房源类型", width="medium")
            }
        )

# ================= 模块4：项目说明（优化：更新描述）=================
elif page == "📝 项目说明":
    st.title("📝 58同城租房数据聚类分析项目说明")
    st.markdown("""
    ### 项目核心功能
    1. **数据处理**：爬取58同城武汉租房数据，完成数据清洗、特征工程；
    2. **聚类分析**：使用 K-Means 算法将房源智能分类（基于价格档次+面积档次+户型）；
    3. **可视化展示**：通过图表直观呈现不同类型房源的分布特征；
    4. **智能推荐**：基于房源类型+用户需求，精准推荐匹配房源。
    
    ### 分类命名规则
    - **价格档次**：经济(<中位85%) / 中档(85%-115%) / 舒适(115%-150%) / 高端(>150%)
    - **面积档次**：紧凑(<45㎡) / 标准(45-70㎡) / 宽敞(70-100㎡) / 大平层(>100㎡)
    - **命名格式**：价格档次 + 面积档次 + 主力户型
    - 例如："经济紧凑1室"、"舒适宽敞2室"、"高端大平层3室"
    
    ### 技术栈
    - **后端**：Python（Pandas/Scikit-learn/Seaborn/pymysql）
    - **前端**：Streamlit（快速搭建数据可视化 Web 界面）
    - **数据存储**：MySQL（存储58同城爬取的真实租房数据）
    
    ### 核心成果
    - 完整的「爬虫→MySQL→数据分析→可视化→推荐」全流程代码；
    - 智能分类系统，名称反映实际数据特征；
    - 可交互的 Web 前端界面，支持多维度房源筛选推荐；
    - 专业可视化图表（房源类型分布/价格-面积散点图/区域单价热力图）。
    """)