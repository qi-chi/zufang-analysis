# -*- coding: utf-8 -*-
"""
数据清洗脚本（修复 detail_url 关联问题）
"""

import pymysql
from pymysql.err import OperationalError

MYSQL_CONFIG = {
    "host": "localhost",
    "port": 3306,
    "user": "root",
    "password": "20041223",
    "database": "spider_db",
    "charset": "utf8mb4"
}

def get_db_connection():
    try:
        conn = pymysql.connect(**MYSQL_CONFIG)
        return conn
    except OperationalError as e:
        print(f"数据库连接失败：{e}")
        return None

def clean_and_create_new_tables():
    conn = get_db_connection()
    if not conn:
        return False
    
    try:
        cursor = conn.cursor()
        conn.autocommit(False)

        cursor.execute("SET sql_mode = (SELECT REPLACE(@@sql_mode, 'ONLY_FULL_GROUP_BY', ''));")

        cursor.execute("DROP TABLE IF EXISTS house_detail_cleaned;")
        cursor.execute("DROP TABLE IF EXISTS house_basic_cleaned;")

        # 1. 创建清洗后基础表（保留原始ID映射）
        create_basic_clean_sql = """
        CREATE TABLE IF NOT EXISTS house_basic_cleaned (
            id INT AUTO_INCREMENT PRIMARY KEY COMMENT '房源基础ID（清洗后）',
            original_id INT COMMENT '原始表ID（用于关联detail_url）',
            title VARCHAR(255) NOT NULL COMMENT '房源标题',
            price VARCHAR(50) COMMENT '租金（元/月）',
            room_type VARCHAR(50) COMMENT '户型',
            area VARCHAR(50) COMMENT '面积（㎡）',
            region VARCHAR(100) COMMENT '所在区域',
            address VARCHAR(255) COMMENT '详细地址',
            crawl_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '爬取时间'
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='58同城租房基础信息表（清洗后）';
        """
        cursor.execute(create_basic_clean_sql)

        # 2. 插入去重数据（保留原始ID）
        insert_basic_clean_sql = """
        INSERT INTO house_basic_cleaned (original_id, title, price, room_type, area, region, address, crawl_time)
        SELECT hb.id, hb.title, hb.price, hb.room_type, hb.area, hb.region, hb.address, hb.crawl_time
        FROM house_basic hb
        INNER JOIN (
            SELECT title, price, room_type, area, region, MIN(id) AS min_id
            FROM house_basic
            GROUP BY title, price, room_type, area, region
        ) AS unique_house ON hb.id = unique_house.min_id
        ORDER BY hb.id;
        """
        cursor.execute(insert_basic_clean_sql)
        basic_count = cursor.rowcount
        print(f"✅ house_basic_cleaned 生成完成，共 {basic_count} 条去重后数据")

        # 3. 创建清洗后详情表
        create_detail_clean_sql = """
        CREATE TABLE IF NOT EXISTS house_detail_cleaned (
            id INT AUTO_INCREMENT PRIMARY KEY COMMENT '详情表ID（清洗后）',
            house_id INT NOT NULL COMMENT '关联清洗后基础表的ID',
            decoration VARCHAR(50) DEFAULT '未知' COMMENT '装修类型',
            orientation VARCHAR(50) DEFAULT '未知' COMMENT '房屋朝向',
            floor VARCHAR(50) DEFAULT '未知' COMMENT '楼层',
            payment VARCHAR(50) DEFAULT '未知' COMMENT '付款方式',
            house_type VARCHAR(50) DEFAULT '未知' COMMENT '房屋类型（整租/合租/公寓）',
            detail_url TEXT COMMENT '详情页链接',
            FOREIGN KEY (house_id) REFERENCES house_basic_cleaned(id) ON DELETE CASCADE
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='58同城租房详情信息表（清洗后）';
        """
        cursor.execute(create_detail_clean_sql)

        # 4. 关联详情表（通过 original_id 精确匹配）
        insert_detail_clean_sql = """
        INSERT INTO house_detail_cleaned (house_id, decoration, orientation, floor, payment, house_type, detail_url)
        SELECT hbc.id, hd.decoration, hd.orientation, hd.floor, hd.payment, hd.house_type, hd.detail_url
        FROM house_basic_cleaned hbc
        JOIN house_detail hd ON hd.house_id = hbc.original_id;
        """
        cursor.execute(insert_detail_clean_sql)
        detail_count = cursor.rowcount
        print(f"✅ house_detail_cleaned 生成完成，共 {detail_count} 条关联后数据")

        cursor.execute("SET sql_mode = @@sql_mode;")

        conn.commit()
        print("\n🎉 数据清洗完成！新表：house_basic_cleaned、house_detail_cleaned")
        return True

    except Exception as e:
        conn.rollback()
        print(f"❌ 清洗失败：{e}")
        return False
    finally:
        cursor.close()
        conn.close()

if __name__ == "__main__":
    clean_and_create_new_tables()
