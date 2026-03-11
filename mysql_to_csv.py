# -*- coding: utf-8 -*-
"""
从MySQL读取58同城爬取的租房数据，导出为CSV（适配现有项目格式）
"""
import pymysql
import pandas as pd
from pymysql.err import OperationalError

# MySQL配置（和爬虫代码保持一致）
MYSQL_CONFIG = {
    "host": "localhost",
    "port": 3306,
    "user": "root",
    "password": "12345678",
    "database": "spider_db",
    "charset": "utf8mb4"
}
TABLE_NAME = "rent_info"

def read_from_mysql():
    """从MySQL读取数据"""
    try:
        # 创建连接
        conn = pymysql.connect(**MYSQL_CONFIG)
        # 读取数据为DataFrame
        sql = f"SELECT * FROM {TABLE_NAME};"
        df = pd.read_sql(sql, conn)
        print(f"✅ 从MySQL读取到 {len(df)} 条数据")
        return df
    except OperationalError as e:
        print(f"❌ 数据库连接失败：{e}")
        return None
    finally:
        conn.close()

def format_data(df):
    """格式化数据（对齐现有项目的字段名）"""
    if df is None or len(df) == 0:
        print("❌ 无数据可格式化")
        return None
    
    # 数据清洗：提取数值型字段（方便后续聚类）
    # 1. 价格：提取数字（如"1500元/月"→1500）
    df["price_num"] = df["price"].str.extract(r'(\d+)').astype(float)
    # 2. 面积：提取数字（如"80㎡"→80.0）
    df["area_num"] = df["area"].str.extract(r'(\d+(\.\d+)?)').iloc[:,0].astype(float)
    # 3. 户型：提取数字（如"2室"→2）
    df["room_num"] = df["room_type"].str.extract(r'(\d+)').astype(float)
    
    # 对齐现有项目的字段名（核心！）
    df_formatted = pd.DataFrame({
        "title": df["title"],               # 房源标题
        "total_price": df["price_num"],     # 总价（租金，对应原数据集的total_price）
        "unit_price": df["price_num"] / df["area_num"].fillna(1),  # 单价（元/㎡）
        "square": df["area_num"],           # 面积（对应原数据集的square）
        "size": df["room_type"],            # 户型（对应原数据集的size）
        "district": df["region"],           # 区域（对应原数据集的district）
        "elevator": 0,                      # 58爬虫无电梯字段，默认填充0
        "address": df["address"]
    })
    
    # 过滤无效数据（价格/面积>0）
    df_formatted = df_formatted[(df_formatted["total_price"] > 0) & (df_formatted["square"] > 0)]
    print(f"✅ 格式化后有效数据：{len(df_formatted)} 条")
    return df_formatted

def save_to_csv(df):
    """保存为CSV（替换原公开数据集）"""
    if df is None:
        return False
    # 保存为58_zufang_raw.csv（后续清洗代码读取这个文件）
    df.to_csv("58_zufang_raw.csv", index=False, encoding="utf-8-sig")
    print(f"✅ 数据已导出为 58_zufang_raw.csv")
    return True

# 主函数
if __name__ == "__main__":
    # 1. 从MySQL读取数据
    df_mysql = read_from_mysql()
    if df_mysql is None:
        exit()
    # 2. 格式化数据
    df_formatted = format_data(df_mysql)
    if df_formatted is None:
        exit()
    # 3. 导出为CSV
    save_to_csv(df_formatted)