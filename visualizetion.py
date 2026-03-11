# -*- coding: utf-8 -*-
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# 设置中文字体
plt.rcParams["font.family"] = ["SimHei", "WenQuanYi Micro Hei", "Heiti TC"]
plt.rcParams["axes.unicode_minus"] = False

# ================= 1. 读取聚类结果 =================
df_clustered = pd.read_csv("zufang_data_clustered.csv", encoding="utf-8-sig")

# ================= 2. 可视化：价格-面积 聚类散点图 =================
plt.figure(figsize=(12, 8))
# 采样1000条数据（避免点太多重叠）
df_sample = df_clustered.sample(n=min(1000, len(df_clustered)), random_state=42)

# 绘制散点图
sns.scatterplot(
    data=df_sample,
    x="square",        # X轴：面积
    y="total_price",   # Y轴：总价
    hue="cluster_label",  # 颜色区分聚类
    palette="tab10",
    s=50,              # 点大小
    alpha=0.7          # 透明度
)

plt.xlabel("建筑面积（㎡）", fontsize=12)
plt.ylabel("房屋总价（万元）", fontsize=12)
plt.title("租房/房产数据 K-Means 聚类结果（价格-面积）", fontsize=14)
plt.legend(title="聚类标签", fontsize=10)
plt.grid(True, alpha=0.3)
plt.savefig("cluster_scatter.png", dpi=300, bbox_inches="tight")
plt.close()

# ================= 3. 可视化：各聚类的单价分布 =================
plt.figure(figsize=(10, 6))
sns.boxplot(
    data=df_clustered,
    x="cluster_label",
    y="unit_price",
    palette="tab10"
)
plt.xlabel("聚类标签", fontsize=12)
plt.ylabel("单价（元/㎡）", fontsize=12)
plt.title("各聚类房源的单价分布", fontsize=14)
plt.grid(True, alpha=0.3, axis="y")
plt.savefig("cluster_unit_price.png", dpi=300, bbox_inches="tight")
plt.close()

print("✅ 可视化完成！生成图表：")
print("- cluster_scatter.png：价格-面积聚类散点图")
print("- cluster_unit_price.png：各聚类单价箱线图")