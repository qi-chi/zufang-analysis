# -*- coding: utf-8 -*-
import pandas as pd
from sklearn.metrics import silhouette_score

# 读取标准化数据和聚类标签
df_scaled = pd.read_csv("zufang_data_scaled.csv", encoding="utf-8-sig")
df_clustered = pd.read_csv("zufang_data_clustered.csv", encoding="utf-8-sig")
cluster_labels = df_clustered["cluster_label"].values

# 计算轮廓系数（越接近1，聚类效果越好）
sil_score = silhouette_score(df_scaled, cluster_labels)
print(f"✅ 聚类轮廓系数：{sil_score:.4f}")
print("📝 解读：")
print("- 轮廓系数>0.5：聚类效果良好")
print("- 轮廓系数>0.7：聚类效果优秀")
print("- 轮廓系数<0.2：聚类效果差，建议调整K值")