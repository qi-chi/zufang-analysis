# -*- coding: utf-8 -*-
import pandas as pd
import numpy as np

# ================= 1. 读取数据（修改这部分！）=================
# 原代码：df = pd.read_csv("zufang_data.csv", encoding="utf-8")
# 新代码：读取从MySQL导出的58爬虫数据
df = pd.read_csv("58_zufang_raw.csv", encoding="utf-8-sig")

print("🔍 58爬虫原始数据信息：")
print(f"数据规模：{df.shape[0]} 行，{df.shape[1]} 列")
print("缺失值统计：")
print(df.isnull().sum()[df.isnull().sum() > 0])

# ================= 2. 数据清洗（后续逻辑不变，复用！）=================
# 保留核心特征
core_features = [
    "total_price",  # 租金（元/月）
    "unit_price",   # 单价（元/㎡）
    "square",       # 面积（㎡）
    "size",         # 户型
    "district",     # 区域
    "elevator"      # 是否有电梯（0/1）
]
df_clean = df[core_features].copy()

# 处理缺失值
df_clean = df_clean.dropna(subset=["total_price", "square"])

# 处理异常值（适配58数据的范围）
df_clean = df_clean[(df_clean["total_price"] > 0) & (df_clean["total_price"] < 20000)]  # 租金0-2万
df_clean = df_clean[(df_clean["square"] > 10) & (df_clean["square"] < 200)]            # 面积10-200㎡
df_clean = df_clean[(df_clean["unit_price"] > 0) & (df_clean["unit_price"] < 500)]     # 单价0-500元/㎡

# 处理电梯字段
df_clean["elevator"] = df_clean["elevator"].fillna(0)
df_clean["elevator"] = df_clean["elevator"].map(lambda x: 1 if x == 1 else 0)

# ================= 3. 保存清洗后的数据 =================
df_clean.to_csv("zufang_data_clean.csv", index=False, encoding="utf-8-sig")

print("\n✅ 58数据清洗完成！")
print(f"清洗后数据规模：{df_clean.shape[0]} 行，{df_clean.shape[1]} 列")
print("清洗后数据预览：")
print(df_clean.head())