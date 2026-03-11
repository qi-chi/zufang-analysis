# -*- coding: utf-8 -*-
import pandas as pd
from sklearn.preprocessing import LabelEncoder, StandardScaler

# ================= 1. 读取清洗后的数据 =================
df_clean = pd.read_csv("zufang_data_clean.csv", encoding="utf-8-sig")

# ================= 2. 特征工程 =================
# 2.1 标签编码：户型（size）、区域（district）
le_size = LabelEncoder()
le_district = LabelEncoder()

df_clean["size_encoded"] = le_size.fit_transform(df_clean["size"].astype(str))
df_clean["district_encoded"] = le_district.fit_transform(df_clean["district"].astype(str))

# 2.2 选择聚类用的特征（全部转为数值型）
cluster_features = [
    "total_price",    # 总价
    "unit_price",     # 单价
    "square",         # 面积
    "elevator",       # 电梯
    "size_encoded",   # 户型编码
    "district_encoded"# 区域编码
]
df_cluster = df_clean[cluster_features].copy()

# 2.3 特征标准化（K-Means对数值尺度敏感，需标准化为均值0、方差1）
scaler = StandardScaler()
df_cluster_scaled = scaler.fit_transform(df_cluster)
# 转为DataFrame方便后续操作
df_cluster_scaled = pd.DataFrame(df_cluster_scaled, columns=cluster_features)

# ================= 3. 保存特征工程后的数据 =================
# 保存标准化后的数据（用于聚类）
df_cluster_scaled.to_csv("zufang_data_scaled.csv", index=False, encoding="utf-8-sig")
# 保存标签编码映射（方便后续解释聚类结果）
size_mapping = pd.DataFrame({
    "户型": le_size.classes_,
    "编码值": range(len(le_size.classes_))
})
district_mapping = pd.DataFrame({
    "区域": le_district.classes_,
    "编码值": range(len(le_district.classes_))
})
size_mapping.to_csv("size_mapping.csv", index=False, encoding="utf-8-sig")
district_mapping.to_csv("district_mapping.csv", index=False, encoding="utf-8-sig")

print("✅ 特征工程完成！")
print("聚类特征预览（标准化后）：")
print(df_cluster_scaled.head())
print("\n户型编码映射：")
print(size_mapping.head())
print("\n区域编码映射：")
print(district_mapping.head())