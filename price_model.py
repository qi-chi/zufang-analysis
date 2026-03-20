# -*- coding: utf-8 -*-
"""
基于当前聚类结果的租金预测模型（修复ID关联问题）
"""

from __future__ import annotations

import os
from pathlib import Path
import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, r2_score
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
from sqlalchemy import create_engine
import pymysql

# ====================== 数据库配置 ======================
MYSQL_CONFIG = {
    "host": "localhost",
    "port": 3306,
    "user": "root",
    "password": "20041223",
    "database": "spider_db",
    "charset": "utf8mb4"
}

def get_db_engine():
    """创建SQLAlchemy数据库引擎"""
    engine_url = f"mysql+pymysql://{MYSQL_CONFIG['user']}:{MYSQL_CONFIG['password']}@{MYSQL_CONFIG['host']}:{MYSQL_CONFIG['port']}/{MYSQL_CONFIG['database']}?charset={MYSQL_CONFIG['charset']}"
    return create_engine(engine_url)

def main() -> None:
    engine = get_db_engine()
    
    # 1. 读取聚类结果表（id 来自 house_basic_cleaned）
    df_clustered = pd.read_sql("""
        SELECT id, title, total_price, square, unit_price, size, district, 
               decoration, orientation, payment, house_type,
               cluster_label, cluster_name
        FROM house_clustered;
    """, con=engine)
    print(f"✅ 读取聚类数据：{len(df_clustered)} 条")

    # 2. 读取清洗后的基础表（ID 与 house_clustered 一致）
    df_basic_cleaned = pd.read_sql("""
        SELECT id, title, price, room_type, area, region, address
        FROM house_basic_cleaned;
    """, con=engine)
    print(f"✅ 读取清洗后基础表数据：{len(df_basic_cleaned)} 条")

    # 3. 读取清洗后的详情表（house_id 与 house_basic_cleaned.id 一致）
    df_detail_cleaned = pd.read_sql("""
        SELECT house_id, decoration, orientation, floor, payment, house_type, detail_url
        FROM house_detail_cleaned;
    """, con=engine)
    print(f"✅ 读取清洗后详情表数据：{len(df_detail_cleaned)} 条")

    # 4. 合并数据：聚类表 + 清洗后基础表（id 一致）
    merged = pd.merge(
        df_clustered,
        df_basic_cleaned,
        left_on="id",
        right_on="id",
        how="left",
        suffixes=("", "_cleaned")
    )

    # 5. 合并详情表（house_id = id）
    merged = pd.merge(
        merged,
        df_detail_cleaned,
        left_on="id",
        right_on="house_id",
        how="left",
        suffixes=("", "_detail")
    )
    print(f"✅ 合并后总数据：{len(merged)} 条")

    # 6. 数据预处理
    merged["total_price"] = pd.to_numeric(merged["total_price"], errors="coerce").fillna(0)
    merged["square"] = pd.to_numeric(merged["square"], errors="coerce").fillna(0)
    merged["unit_price"] = pd.to_numeric(merged["unit_price"], errors="coerce").fillna(0)
    merged["size"] = pd.to_numeric(merged["size"], errors="coerce").fillna(0)

    # 7. 特征编码
    le_district = LabelEncoder()
    le_size = LabelEncoder()
    le_decoration = LabelEncoder()
    le_orientation = LabelEncoder()
    le_floor = LabelEncoder()

    merged["district_enc"] = le_district.fit_transform(merged["district"].astype(str))
    merged["size_enc"] = le_size.fit_transform(merged["size"].astype(str))
    merged["decoration_enc"] = le_decoration.fit_transform(merged["decoration"].astype(str))
    merged["orientation_enc"] = le_orientation.fit_transform(merged["orientation"].astype(str))
    merged["floor_enc"] = le_floor.fit_transform(merged["floor"].astype(str))

    # 8. 训练模型
    features = [
        "district_enc", "square", "size_enc", 
        "decoration_enc", "orientation_enc", "floor_enc",
        "cluster_label", "unit_price"
    ]
    target = "total_price"

    X = merged[features].to_numpy(dtype=float)
    y = merged[target].to_numpy(dtype=float)

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.25, random_state=42)

    model = RandomForestRegressor(
        n_estimators=200,
        random_state=42,
        n_jobs=-1,
    )
    model.fit(X_train, y_train)

    # 9. 模型评估
    y_pred = model.predict(X_test)
    mae = mean_absolute_error(y_test, y_pred)
    r2 = r2_score(y_test, y_pred)
    print(f"\n📊 模型评估：MAE={mae:.2f} 元，R²={r2:.3f}")

    # 10. 全量数据预测
    model.fit(X, y)
    merged["pred_price"] = model.predict(X)

    print("\n🔍 示例预测结果（前5行）：")
    print(merged[["district", "total_price", "pred_price", "square", "title", "detail_url"]].head())

    # 11. 写入前端CSV
    root = Path(__file__).resolve().parent
    out_csv = root / "frontend" / "public" / "data" / "houses_enriched.csv"
    os.makedirs(out_csv.parent, exist_ok=True)
    
    # 只保留前端需要的字段
    output_cols = [
        "total_price", "unit_price", "square", "size", "district",
        "cluster_label", "cluster_name", "district_enc", "size_enc",
        "pred_price", "title", "address", "decoration", "orientation",
        "payment", "house_type", "floor", "detail_url"
    ]
    output_cols = [c for c in output_cols if c in merged.columns]
    merged[output_cols].to_csv(out_csv, index=False, encoding="utf-8-sig")
    
    print(f"\n✅ 已成功生成前端数据文件：{out_csv}")
    print(f"✅ CSV文件包含字段：{output_cols}")

    # 同时复制到 dist 目录
    dist_csv = root / "frontend" / "dist" / "data" / "houses_enriched.csv"
    os.makedirs(dist_csv.parent, exist_ok=True)
    merged[output_cols].to_csv(dist_csv, index=False, encoding="utf-8-sig")
    print(f"✅ 已同步到 dist 目录：{dist_csv}")

    engine.dispose()

if __name__ == "__main__":
    main()
