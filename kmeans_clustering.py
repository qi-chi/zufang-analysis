# -*- coding: utf-8 -*-
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
import pymysql
from sqlalchemy import create_engine

# ====================== 数据库配置 ======================
MYSQL_CONFIG = {
    "host": "localhost",
    "port": 3306,
    "user": "root",
    #"password": "12345678",
    "password": "20041223",
    "database": "spider_db",
    "charset": "utf8mb4"
}

# 简化字体配置
plt.rcParams["font.family"] = ["SimHei", "Microsoft YaHei"]
plt.rcParams["axes.unicode_minus"] = False

# ====================== 数据库工具函数（彻底修复）======================
def get_sqlalchemy_engine():
    """改用SQLAlchemy引擎读取数据"""
    try:
        engine_url = f"mysql+pymysql://{MYSQL_CONFIG['user']}:{MYSQL_CONFIG['password']}@{MYSQL_CONFIG['host']}:{MYSQL_CONFIG['port']}/{MYSQL_CONFIG['database']}?charset={MYSQL_CONFIG['charset']}"
        engine = create_engine(engine_url)
        return engine
    except Exception as e:
        print(f"❌ 创建SQLAlchemy引擎失败：{e}")
        return None

def get_mysql_connection():
    """创建原生pymysql连接"""
    try:
        conn = pymysql.connect(
            host=MYSQL_CONFIG['host'],
            port=MYSQL_CONFIG['port'],
            user=MYSQL_CONFIG['user'],
            password=MYSQL_CONFIG['password'],
            database=MYSQL_CONFIG['database'],
            charset=MYSQL_CONFIG['charset'],
            cursorclass=pymysql.cursors.DictCursor
        )
        return conn
    except Exception as e:
        print(f"❌ 数据库连接失败：{e}")
        return None

def create_cluster_tables():
    """创建表（修复连接状态判断）"""
    conn = get_mysql_connection()
    if not conn:
        return False
    
    try:
        cursor = conn.cursor()
        
        # 1. 创建house_clustered表
        cursor.execute("DROP TABLE IF EXISTS house_clustered;")
        cursor.execute("""
CREATE TABLE house_clustered (id INT PRIMARY KEY, title VARCHAR(500) NOT NULL, total_price FLOAT, square FLOAT, unit_price FLOAT, size INT, district VARCHAR(100), decoration VARCHAR(50), orientation VARCHAR(50), payment VARCHAR(50), house_type VARCHAR(50), cluster_label INT, cluster_name VARCHAR(100)) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
        """)
        
        # 2. 创建cluster_analysis表
        cursor.execute("DROP TABLE IF EXISTS cluster_analysis;")
        cursor.execute("""
CREATE TABLE cluster_analysis (cluster_name VARCHAR(100) PRIMARY KEY, price_mean FLOAT, price_median FLOAT, price_min FLOAT, price_max FLOAT, unit_price_mean FLOAT, unit_price_median FLOAT, square_mean FLOAT, square_median FLOAT, square_min FLOAT, square_max FLOAT, main_size VARCHAR(50), main_district VARCHAR(100)) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
        """)
        
        conn.commit()
        print("✅ 成功创建聚类结果表（house_clustered/cluster_analysis）")
        return True
    except Exception as e:
        print(f"❌ 创建表失败：{e}")
        return False
    finally:
        # 修复：直接关闭连接，无需判断closed属性（pymysql无此属性）
        try:
            conn.close()
        except:
            pass

def insert_cluster_data(df_clean, cluster_analysis):
    """批量插入数据（修复连接状态判断）"""
    conn = get_mysql_connection()
    if not conn:
        return False
    
    try:
        cursor = conn.cursor()
        
        # 1. 插入house_clustered
        insert_sql = """
INSERT INTO house_clustered (id, title, total_price, square, unit_price, size, district, decoration, orientation, payment, house_type, cluster_label, cluster_name) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s);
        """
        
        # 数据预处理
        df_insert = df_clean.copy()
        df_insert['title'] = df_insert['title'].str[:500].fillna("未知")
        df_insert['total_price'] = pd.to_numeric(df_insert['total_price'], errors='coerce').fillna(0)
        df_insert['square'] = pd.to_numeric(df_insert['square'], errors='coerce').fillna(0)
        df_insert['unit_price'] = pd.to_numeric(df_insert['unit_price'], errors='coerce').fillna(0)
        df_insert['size'] = pd.to_numeric(df_insert['size'], errors='coerce').fillna(0)
        df_insert = df_insert.fillna("未知")
        
        data_list = []
        for _, row in df_insert.iterrows():
            data_list.append((
                int(row['id']),
                str(row['title']),
                float(row['total_price']),
                float(row['square']),
                float(row['unit_price']),
                int(row['size']),
                str(row['district']),
                str(row['decoration']),
                str(row['orientation']),
                str(row['payment']),
                str(row['house_type']),
                int(row['cluster_label']),
                str(row['cluster_name'])
            ))
        
        cursor.executemany(insert_sql, data_list)
        
        # 2. 插入cluster_analysis
        analysis_insert_sql = """
INSERT INTO cluster_analysis (cluster_name, price_mean, price_median, price_min, price_max, unit_price_mean, unit_price_median, square_mean, square_median, square_min, square_max, main_size, main_district) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s);
        """
        
        analysis_data = []
        for idx, row in cluster_analysis.iterrows():
            analysis_data.append((
                str(idx),
                float(row['租金均值']),
                float(row['租金中位']),
                float(row['租金最低']),
                float(row['租金最高']),
                float(row['单价均值']),
                float(row['单价中位']),
                float(row['面积均值']),
                float(row['面积中位']),
                float(row['面积最小']),
                float(row['面积最大']),
                str(row['主力户型']),
                str(row['主力区域'])
            ))
        
        cursor.executemany(analysis_insert_sql, analysis_data)
        
        conn.commit()
        print(f"✅ 成功插入 {len(data_list)} 条聚类房源数据")
        print(f"✅ 成功插入 {len(analysis_data)} 条聚类统计数据")
        return True
    except Exception as e:
        print(f"❌ 插入数据失败：{e}")
        conn.rollback()
        return False
    finally:
        # 修复：直接关闭连接，无需判断closed属性
        try:
            conn.close()
        except:
            pass

# ====================== 数据加载与预处理 =======================
def load_and_preprocess_data():
    """数据加载与预处理（最终版）"""
    engine = get_sqlalchemy_engine()
    if not engine:
        return None, None, None
    
    try:
        # 1. 读取数据
        query = "SELECT id, title, price_num, area_num, price_per_sqm, room_num, region, decoration, orientation, payment, house_type FROM house_features;"
        df_raw = pd.read_sql(query, engine)
        print(f"✅ 从数据库读取 {len(df_raw)} 条原始特征数据")
        
        # 2. 字段重命名 + 强制类型转换
        df_clean = df_raw.rename(columns={
            'price_num': 'total_price',
            'area_num': 'square',
            'price_per_sqm': 'unit_price',
            'room_num': 'size',
            'region': 'district'
        })
        
        # 强制转换数值字段
        df_clean['total_price'] = pd.to_numeric(df_clean['total_price'], errors='coerce').fillna(0)
        df_clean['square'] = pd.to_numeric(df_clean['square'], errors='coerce').fillna(0)
        df_clean['unit_price'] = pd.to_numeric(df_clean['unit_price'], errors='coerce').fillna(0)
        df_clean['size'] = pd.to_numeric(df_clean['size'], errors='coerce').fillna(0)
        
        # 3. 数据清洗
        df_clean = df_clean[(df_clean['total_price'] >= 500) & (df_clean['total_price'] <= 50000)]
        df_clean = df_clean[(df_clean['square'] >= 20) & (df_clean['square'] <= 500)]
        df_clean = df_clean[(df_clean['unit_price'] >= 5) & (df_clean['unit_price'] <= 200)]
        df_clean = df_clean.dropna(subset=['total_price', 'square', 'unit_price', 'size', 'district'])
        df_clean = df_clean.reset_index(drop=True)
        
        print(f"✅ 数据清洗完成，剩余 {len(df_clean)} 条有效数据")
        
        # 4. 特征标准化
        cluster_features = ['total_price', 'square', 'unit_price', 'size']
        scaler = StandardScaler()
        df_scaled = df_clean[cluster_features].copy()
        df_scaled[cluster_features] = scaler.fit_transform(df_scaled[cluster_features])
        
        print(f"✅ 特征标准化完成，聚类特征：{cluster_features}")
        return df_clean, df_scaled, cluster_features
    
    except Exception as e:
        print(f"❌ 数据预处理失败：{e}")
        return None, None, None
    finally:
        pass

def analyze_and_name_clusters(df_clean, cluster_labels):
    """生成聚类名称"""
    df_clean = df_clean.copy()
    df_clean['cluster_label'] = cluster_labels
    
    price_median = df_clean['total_price'].median()
    square_median = df_clean['square'].median()
    
    cluster_stats = df_clean.groupby('cluster_label').agg({
        'total_price': ['mean', 'median', 'std'],
        'unit_price': ['mean', 'median'],
        'square': ['mean', 'median'],
        'size': lambda x: x.mode().iloc[0] if not x.mode().empty else 0,
        'district': lambda x: x.mode().iloc[0] if not x.mode().empty else "未知"
    }).round(2)
    
    cluster_stats.columns = ['price_mean', 'price_median', 'price_std', 
                              'unit_price_mean', 'unit_price_median',
                              'square_mean', 'square_median',
                              'main_size', 'main_district']
    
    cluster_name_mapping = {}
    for cluster_id in cluster_stats.index:
        row = cluster_stats.loc[cluster_id]
        
        if row['price_median'] < price_median * 0.85:
            price_level = "经济"
        elif row['price_median'] < price_median * 1.15:
            price_level = "中档"
        elif row['price_median'] < price_median * 1.5:
            price_level = "舒适"
        else:
            price_level = "高端"
        
        if row['square_median'] < 45:
            area_level = "紧凑"
        elif row['square_median'] < 70:
            area_level = "标准"
        elif row['square_median'] < 100:
            area_level = "宽敞"
        else:
            area_level = "大平层"
        
        
        cluster_name_mapping[cluster_id] = f"{price_level}{area_level}"
    
    return cluster_name_mapping, cluster_stats

# ====================== 主程序 =======================
if __name__ == "__main__":
    # 1. 创建表
    if not create_cluster_tables():
        print("❌ 创建表失败，退出程序")
        exit()
    
    # 2. 加载数据
    df_clean, df_scaled, cluster_features = load_and_preprocess_data()
    if df_clean is None:
        exit()
    
    # 3. 肘部法则选K
    print("\n📊 计算最优聚类数...")
    inertia = []
    k_range = range(2, 11)
    for k in k_range:
        kmeans = KMeans(n_clusters=k, random_state=42, n_init=10)
        kmeans.fit(df_scaled)
        inertia.append(kmeans.inertia_)
    
    # 绘制肘部图
    plt.figure(figsize=(10, 6))
    plt.plot(k_range, inertia, marker="o")
    plt.xlabel("聚类数量 K")
    plt.ylabel("簇内平方和（Inertia）")
    plt.title("K-Means 肘部法则")
    plt.grid(True)
    plt.savefig("elbow_method.png")
    plt.close()
    
    # 4. 执行聚类
    best_k = 5
    kmeans = KMeans(n_clusters=best_k, random_state=42, n_init=10)
    cluster_labels = kmeans.fit_predict(df_scaled)
    
    # 5. 生成聚类名称
    cluster_name_mapping, _ = analyze_and_name_clusters(df_clean, cluster_labels)
    df_clean["cluster_label"] = cluster_labels
    df_clean["cluster_name"] = df_clean["cluster_label"].map(cluster_name_mapping)
    
    # 6. 生成聚类统计
    cluster_analysis = df_clean.groupby("cluster_name").agg({
        "total_price": ["mean", "median", "min", "max"],
        "unit_price": ["mean", "median"],
        "square": ["mean", "median", "min", "max"],
        "size": lambda x: x.mode().iloc[0] if not x.mode().empty else 0,
        "district": lambda x: x.mode().iloc[0] if not x.mode().empty else "未知"
    }).round(2)
    cluster_analysis.columns = ['租金均值', '租金中位', '租金最低', '租金最高',
                                '单价均值', '单价中位',
                                '面积均值', '面积中位', '面积最小', '面积最大',
                                '主力户型', '主力区域']
    
    # 7. 打印结果
    print("\n🏷️  聚类名称：")
    for cid, name in cluster_name_mapping.items():
        print(f"  聚类 {cid}: {name}")
    
    print(f"\n✅ 聚类完成（K={best_k}），各聚类数量：")
    print(df_clean["cluster_name"].value_counts())
    
    print("\n📋 聚类特征：")
    print(cluster_analysis)
    
    # 8. 绘制饼图
    plt.figure(figsize=(10, 8))
    cluster_count = df_clean["cluster_name"].value_counts()
    plt.pie(cluster_count, labels=cluster_count.index, autopct="%1.1f%%", startangle=90)
    plt.title("各类型房源占比")
    plt.savefig("cluster_pie.png")
    plt.close()
    
    # 9. 入库
    if insert_cluster_data(df_clean, cluster_analysis):
        print("\n🎉 所有聚类结果已成功入库！")
        # 验证入库结果
        engine = get_sqlalchemy_engine()
        if engine:
            verify_df = pd.read_sql("SELECT cluster_name, COUNT(*) as count FROM house_clustered GROUP BY cluster_name;", engine)
            print("\n🔍 入库结果验证：")
            for _, row in verify_df.iterrows():
                print(f"  {row['cluster_name']}: {row['count']} 条")
    else:
        print("\n❌ 聚类结果入库失败！")