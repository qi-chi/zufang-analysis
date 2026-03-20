from sqlalchemy import Column, Integer, String
from database import Base

# 用户表模型（自动创建users表）
class User(Base):
    __tablename__ = "users"  # 数据库表名
    
    # 字段定义（关键：给String加长度）
    id = Column(Integer, primary_key=True, index=True)  # 主键ID，自增
    # 用户名：VARCHAR(32)（长度32，满足3-16位的校验）
    username = Column(String(32), unique=True, index=True, nullable=False)  
    # 密码：VARCHAR(128)（存储加密后的密码，长度足够）
    password = Column(String(128), nullable=False)  
    # 邮箱：VARCHAR(64)（满足邮箱长度）
    email = Column(String(64), unique=True, index=True, nullable=True)  