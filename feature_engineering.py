import pymysql
import pandas as pd
import numpy as np
from pymysql.err import OperationalError
from sqlalchemy import create_engine
from sqlalchemy.types import Integer, Float, String  # 新增SQLAlchemy类型导入

# ====================== 配置区 ======================
MYSQL_CONFIG = {
    "host": "localhost",
    "port": 3306,
    "user": "root",
    #"password": "12345678",
    "password": "20041223",
    "database": "spider_db",
    "charset": "utf8mb4"
}

# ====================== 数据库连接（优化+修复）======================
def get_sqlalchemy_engine():
    """创建SQLAlchemy引擎（统一用于读取+保存，消除警告）"""
    try:
        engine_url = f"mysql+pymysql://{MYSQL_CONFIG['user']}:{MYSQL_CONFIG['password']}@{MYSQL_CONFIG['host']}:{MYSQL_CONFIG['port']}/{MYSQL_CONFIG['database']}?charset={MYSQL_CONFIG['charset']}"
        engine = create_engine(engine_url)
        return engine
    except Exception as e:
        print(f"创建SQLAlchemy引擎失败：{e}")
        return None

# ====================== 读取清洗后数据（消除警告）=====================
def get_cleaned_data():
    """读取清洗后数据（用SQLAlchemy引擎，消除pandas警告）"""
    engine = get_sqlalchemy_engine()
    if not engine:
        return None
    
    try:
        query = """
        SELECT 
            hbc.*, 
            hdc.decoration, 
            hdc.orientation, 
            hdc.payment, 
            hdc.house_type
        FROM house_basic_cleaned hbc
        LEFT JOIN house_detail_cleaned hdc ON hbc.id = hdc.house_id;
        """
        df = pd.read_sql(query, engine)
        print(f"✅ 成功读取 {len(df)} 条清洗后数据")
        return df
    except Exception as e:
        print(f"❌ 读取数据失败：{e}")
        return None
    finally:
        engine.dispose()

# ====================== 特征工程核心函数（无楼层）======================
def feature_engineering(df):
    """特征工程主函数（无楼层特征）"""
    df_feat = df.copy()
    
    # 1. 数值特征提取
    df_feat['price_num'] = df_feat['price'].str.extract(r'(\d+)').astype(float)
    df_feat['area_num'] = df_feat['area'].str.extract(r'(\d+\.?\d*)').astype(float)
    df_feat['room_num'] = df_feat['room_type'].str.extract(r'(\d+)').fillna(0).astype(int)
    
    # 2. 衍生特征
    df_feat['price_per_sqm'] = df_feat['price_num'] / df_feat['area_num']
    df_feat['price_per_sqm'] = df_feat['price_per_sqm'].replace([np.inf, -np.inf], np.nan).fillna(0)
    
    # 户型分类
    def classify_room_type(room_num):
        if room_num == 1:
            return '单间'
        elif 2 <= room_num <= 3:
            return '普通住宅'
        elif room_num >= 4:
            return '大户型'
        else:
            return '未知'
    df_feat['room_category'] = df_feat['room_num'].apply(classify_room_type)
    
    # 3. 类别特征编码
    deco_mapping = {'未知': 0, '简装': 1, '精装': 2, '毛坯': 3}
    df_feat['decoration_code'] = df_feat['decoration'].map(deco_mapping).fillna(0).astype(int)
    
    ori_mapping = {'未知': 0, '朝北': 1, '朝西': 2, '朝东': 3, '朝南': 4, '西南': 5, '东南': 6, '南北': 7}
    df_feat['orientation_code'] = df_feat['orientation'].map(ori_mapping).fillna(0).astype(int)
    
    pay_mapping = {'未知': 0, '月付': 1, '押一付一': 2, '季付': 3, '押一付三': 4}
    df_feat['payment_code'] = df_feat['payment'].map(pay_mapping).fillna(0).astype(int)
    
    house_type_mapping = {'未知': 0, '合租': 1, '整租': 2, '公寓': 3}
    df_feat['house_type_code'] = df_feat['house_type'].map(house_type_mapping).fillna(0).astype(int)
    
    # 4. 区域one-hot编码
    region_dummies = pd.get_dummies(df_feat['region'], prefix='region', dtype=int)
    df_feat = pd.concat([df_feat, region_dummies], axis=1)
    
    # 5. 特征筛选
    keep_features = [
        'id', 'title', 'price_num', 'area_num', 'room_num', 'price_per_sqm',
        'decoration_code', 'orientation_code', 'payment_code', 'house_type_code',
        'region', 'decoration', 'orientation', 'payment', 'house_type', 'room_category'
    ] + list(region_dummies.columns)
    
    df_feat = df_feat[keep_features].fillna(0)
    print(f"✅ 特征工程完成！生成 {len(df_feat.columns)} 个特征（无楼层）")
    return df_feat

# ====================== 特征保存（修复dtype报错）======================
def save_features_to_mysql(df_feat):
    """保存特征表（用SQLAlchemy类型，修复dtype报错）"""
    engine = get_sqlalchemy_engine()
    if not engine:
        return False
    
    try:
        # 修复核心：使用SQLAlchemy的类型对象，而非字符串
        dtype_mapping = {
            'id': Integer(),  # SQLAlchemy Integer类型
            'price_num': Float(),  # SQLAlchemy Float类型
            'area_num': Float(),
            'room_num': Integer(),
            'title': String(255),  # 文本字段指定长度
            'region': String(100)
        }
        
        df_feat.to_sql(
            name='house_features',
            con=engine,
            if_exists='replace',
            index=False,
            chunksize=100,
            dtype=dtype_mapping  # 传入正确的类型映射
        )
        print(f"✅ 特征表 house_features 保存成功（共 {len(df_feat)} 条数据）")
        return True
    except Exception as e:
        print(f"❌ 保存特征失败：{e}")
        return False
    finally:
        engine.dispose()

# ====================== 主程序 ======================
if __name__ == "__main__":
    # 1. 读取数据
    df_clean = get_cleaned_data()
    if df_clean is None or len(df_clean) == 0:
        print("❌ 无清洗后数据，退出")
        exit()
    
    # 2. 特征工程
    df_features = feature_engineering(df_clean)
    
    # 3. 保存数据
    save_features_to_mysql(df_features)
    
    # 4. 打印结果
    print("\n📊 核心特征示例（前5条）：")
    core_cols = ['id', 'price_num', 'area_num', 'room_num', 'price_per_sqm', 'region', 'decoration']
    print(df_features[core_cols].head())
    
    print("\n📈 核心数值特征统计：")
    print(df_features[['price_num', 'area_num', 'room_num', 'price_per_sqm']].describe())