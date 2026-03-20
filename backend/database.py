from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
import os

# ========== 核心修改：MySQL 连接配置 ==========
# 替换成你的 MySQL 实际配置
MYSQL_USER = "root"          # MySQL 用户名（默认 root）
MYSQL_PASSWORD = "20041223"  # 你的 MySQL 密码（安装时设置的）
MYSQL_HOST = "localhost"     # MySQL 主机（本地就是 localhost）
MYSQL_PORT = 3306            # MySQL 端口（默认 3306）
MYSQL_DB = "spider_db"       # 要连接的数据库名（需要先手动创建）

# MySQL 连接 URL 格式：mysql+pymysql://用户名:密码@主机:端口/数据库名
SQLALCHEMY_DATABASE_URL = f"mysql+pymysql://{MYSQL_USER}:{MYSQL_PASSWORD}@{MYSQL_HOST}:{MYSQL_PORT}/{MYSQL_DB}"

# ========== 创建 MySQL 引擎 ==========
# 移除 SQLite 的 check_same_thread，增加 MySQL 连接池配置
engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    # MySQL 连接池配置（可选，优化性能）
    pool_size=10,
    max_overflow=20,
    pool_recycle=3600,  # 1小时回收连接，避免超时
    echo=False  # 关闭 SQL 日志，减少输出
)

# 创建会话
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# 基础模型类
Base = declarative_base()

# 依赖函数：获取数据库连接
def get_db():
    db = SessionLocal()
    try:
        yield db
    except Exception as e:
        db.rollback()  # 出错时回滚
        raise e
    finally:
        db.close()