# -*- coding: utf-8 -*-
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score

# 设置中文字体（避免图表中文乱码）
plt.rcParams["font.family"] = ["SimHei", "Microsoft YaHei", "Heiti TC"]  # 优先用微软雅黑，兼容性更好
plt.rcParams["axes.unicode_minus"] = False  # 解决负号显示问题

# ================= 核心新增：定义聚类名称映射（关键！）=================
# 你可以根据自己的数据特征修改这些名称，比如：
# 0: 刚需小户型（低租金、小面积）
# 1: 改善型两居（中等租金、中等面积）
# 2: 高端大户型（高租金、大面积）
# 3: 核心区小面积（高单价、核心区域）
# 4: 远城区大面积（低单价、远城区）
cluster_name_mapping = {
    0: "刚需小户型",
    1: "改善型两居",
    2: "高端大户型",
    3: "核心区小面积",
    4: "远城区大面积"
}

# ================= 1. 读取标准化后的特征数据 =================
df_scaled = pd.read_csv("zufang_data_scaled.csv", encoding="utf-8-sig")

# ================= 2. 确定最优聚类数（肘部法则） =================
print("🔍 计算最优聚类数...")
inertia = []  # 簇内平方和
k_range = range(2, 11)  # 测试2-10个聚类
for k in k_range:
    kmeans = KMeans(n_clusters=k, random_state=42, n_init=10)
    kmeans.fit(df_scaled)
    inertia.append(kmeans.inertia_)

# 绘制肘部法则图（保持不变）
plt.figure(figsize=(10, 6))
plt.plot(k_range, inertia, marker="o")
plt.xlabel("聚类数量 K")
plt.ylabel("簇内平方和（Inertia）")
plt.title("K-Means 肘部法则（确定最优K）")
plt.grid(True)
plt.savefig("elbow_method.png", dpi=300, bbox_inches="tight")
plt.close()

# ================= 3. 执行K-Means聚类（选择最优K，这里选5） =================
best_k = 5  # 根据肘部法则，通常5类适合租房数据
kmeans = KMeans(n_clusters=best_k, random_state=42, n_init=10)
cluster_labels = kmeans.fit_predict(df_scaled)

# 将聚类结果合并到原始清洗数据中
df_clean = pd.read_csv("zufang_data_clean.csv", encoding="utf-8-sig")
df_clean["cluster_label"] = cluster_labels

# ================= 核心修改1：新增「聚类名称」列（替换数字标签）=================
df_clean["cluster_name"] = df_clean["cluster_label"].map(cluster_name_mapping)

# ================= 4. 分析聚类结果（显示新名称） =================
print(f"\n✅ K-Means 聚类完成（K={best_k}）！")
print("各聚类的房源数量：")
# 按新名称统计数量
cluster_count = df_clean["cluster_name"].value_counts().sort_index()
print(cluster_count)

# 计算各聚类的核心特征均值（反标准化，方便理解）
# 核心修改2：按新名称分组分析
cluster_analysis = df_clean.groupby("cluster_name").agg({
    "total_price": "mean",
    "unit_price": "mean",
    "square": "mean",
    "elevator": "mean",
    "size": lambda x: x.mode().iloc[0] if not x.mode().empty else "",
    "district": lambda x: x.mode().iloc[0] if not x.mode().empty else ""
}).round(2)

print("\n各聚类的核心特征（均值/众数）：")
print(cluster_analysis)

# ================= 5. 保存聚类结果（包含新名称） =================
df_clean.to_csv("zufang_data_clustered.csv", index=False, encoding="utf-8-sig")
cluster_analysis.to_csv("cluster_analysis.csv", index=True, encoding="utf-8-sig")

print("\n📁 结果文件：")
print("- zufang_data_clustered.csv：带聚类标签+名称的完整数据")
print("- cluster_analysis.csv：各聚类特征分析（用新名称）")
print("- elbow_method.png：肘部法则图")

# ================= 可选：新增聚类分布饼图（用新名称）=================
plt.figure(figsize=(8, 8))
# 用新名称绘制饼图
plt.pie(
    cluster_count,
    labels=cluster_count.index,  # 直接用新名称（如“刚需小户型”）
    autopct="%1.1f%%",
    startangle=90,
    colors=plt.cm.tab10.colors
)
plt.title("各类型房源数量占比", fontsize=14, pad=20)
plt.savefig("cluster_pie.png", dpi=300, bbox_inches="tight")
plt.close()
print("- cluster_pie.png：各类型房源占比饼图（新增）")