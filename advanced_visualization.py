# -*- coding: utf-8 -*-
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from sqlalchemy import create_engine
import pymysql

# ====================== 数据库配置 ======================
MYSQL_CONFIG = {
    "host": "localhost",
    "port": 3306,
    "user": "root",
    "password": "12345678",
    "database": "spider_db",
    "charset": "utf8mb4"
}

# 创建数据库连接引擎
engine = create_engine(
    f"mysql+pymysql://{MYSQL_CONFIG['user']}:{MYSQL_CONFIG['password']}@{MYSQL_CONFIG['host']}:{MYSQL_CONFIG['port']}/{MYSQL_CONFIG['database']}?charset={MYSQL_CONFIG['charset']}"
)

# 设置中文字体（兼容更多系统）
plt.rcParams["font.family"] = ["SimHei", "Microsoft YaHei"]
plt.rcParams["axes.unicode_minus"] = False

# ====================== 从数据库读取聚类结果 ======================
# 直接读取 house_clustered 表（替代原 CSV 读取）
df_clustered = pd.read_sql("""
    SELECT id, total_price, square, unit_price, size, district, cluster_label, cluster_name
    FROM house_clustered;
""", con=engine)

print(f"✅ 从数据库读取 {len(df_clustered)} 条聚类结果数据")

# ================= 1. 聚类分布饼图 =================
plt.figure(figsize=(8, 8))
cluster_count = df_clustered["cluster_label"].value_counts()

# 这里用你实际生成的聚类名称（和之前代码保持一致）
cluster_names = {
    0: "经济紧凑1室",
    1: "舒适大平层2室",
    2: "中档标准1室",
    3: "经济标准1室",
    4: "中档宽敞2室"
}

labels = [f"{cluster_names[i]}（{count}套）" for i, count in cluster_count.items()]

# 绘制饼图
plt.pie(
    cluster_count, 
    labels=labels,
    autopct="%1.1f%%", 
    startangle=90,
    colors=plt.cm.tab10.colors
)
plt.title("各聚类房源数量占比", fontsize=14, pad=20)
plt.savefig("cluster_pie.png", dpi=300, bbox_inches="tight")
plt.close()
print("✅ 聚类饼图生成完成：cluster_pie.png")

# ================= 2. 区域-单价热力图（适配浮点数） =================
# 取Top8区域（避免太多区域导致图表拥挤）
top_districts = df_clustered["district"].value_counts().head(8).index
df_heatmap = df_clustered[df_clustered["district"].isin(top_districts)]

# 计算各区域-各聚类的单价均值
heatmap_data = df_heatmap.pivot_table(
    index="district",
    columns="cluster_label",
    values="unit_price",
    aggfunc="mean"
).round(0)

# 绘制热力图
plt.figure(figsize=(12, 8))
sns.heatmap(
    heatmap_data, 
    annot=True, 
    cmap="YlGnBu", 
    fmt=".0f",
    linewidths=0.5,
    cbar_kws={"label": "单价（元/㎡）"}
)
plt.xlabel("聚类标签", fontsize=12)
plt.ylabel("区域", fontsize=12)
plt.title("各区域-各聚类房源单价热力图（元/㎡）", fontsize=14, pad=20)
plt.tight_layout()
plt.savefig("district_price_heatmap.png", dpi=300, bbox_inches="tight")
plt.close()
print("✅ 区域单价热力图生成完成：district_price_heatmap.png")

print("\n🎉 进阶可视化全部完成！生成2张专业图表：")
print("- cluster_pie.png：各聚类房源占比饼图")
print("- district_price_heatmap.png：区域-聚类单价热力图")

# 关闭数据库连接
engine.dispose()