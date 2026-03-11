# -*- coding: utf-8 -*-
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# 设置中文字体（兼容更多系统）
plt.rcParams["font.family"] = ["SimHei", "Microsoft YaHei", "Heiti TC"]
plt.rcParams["axes.unicode_minus"] = False

# 读取聚类结果数据
df_clustered = pd.read_csv("zufang_data_clustered.csv", encoding="utf-8-sig")

# ================= 1. 聚类分布饼图 =================
plt.figure(figsize=(8, 8))
cluster_count = df_clustered["cluster_label"].value_counts()

cluster_names = {
    0: "刚需小户型",
    1: "改善型两居",
    2: "高端大户型",
    3: "核心区小面积",
    4: "远城区大面积"
}

labels = [f"{cluster_names[i]}（{count}套）" for i, count in cluster_count.items()]

# 添加标签和百分比
plt.pie(
    cluster_count, 
    labels=labels,
    autopct="%1.1f%%", 
    startangle=90,
    colors=plt.cm.tab10.colors  # 配色更美观
)
plt.title("各聚类房源数量占比", fontsize=14, pad=20)
plt.savefig("cluster_pie.png", dpi=300, bbox_inches="tight")
plt.close()
print("✅ 聚类饼图生成完成：cluster_pie.png")

# ================= 2. 区域-单价热力图（适配浮点数） =================
# 取Top8区域（避免太多区域导致图表拥挤）
top_districts = df_clustered["district"].value_counts().head(8).index
df_heatmap = df_clustered[df_clustered["district"].isin(top_districts)]

# 计算各区域-各聚类的单价均值（保留0位小数，转为浮点数）
heatmap_data = df_heatmap.pivot_table(
    index="district",
    columns="cluster_label",
    values="unit_price",
    aggfunc="mean"
).round(0)  # 保留0位小数，但仍为浮点数

# 修复：fmt=".0f" 适配浮点数，显示为整数格式
plt.figure(figsize=(12, 8))
sns.heatmap(
    heatmap_data, 
    annot=True, 
    cmap="YlGnBu", 
    fmt=".0f",  # 关键修复：浮点数转整数格式显示
    linewidths=0.5,  # 添加网格线，更清晰
    cbar_kws={"label": "单价（元/㎡）"}  # 色条标签
)
plt.xlabel("聚类标签", fontsize=12)
plt.ylabel("区域", fontsize=12)
plt.title("各区域-各聚类房源单价热力图（元/㎡）", fontsize=14, pad=20)
plt.tight_layout()  # 自动调整布局，避免标签截断
plt.savefig("district_price_heatmap.png", dpi=300, bbox_inches="tight")
plt.close()
print("✅ 区域单价热力图生成完成：district_price_heatmap.png")

print("\n🎉 进阶可视化全部完成！生成2张专业图表：")
print("- cluster_pie.png：各聚类房源占比饼图")
print("- district_price_heatmap.png：区域-聚类单价热力图")