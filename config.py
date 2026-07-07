import os
from urllib.parse import quote_plus


# SQLite 本地演示配置：
# 默认使用 SQLite，不需要安装或启动额外数据库服务。
# Flask-SQLAlchemy 会把相对路径 sqlite:///railway_ticket.db 放到 instance/railway_ticket.db。
SQLITE_DATABASE_URI = "sqlite:///railway_ticket.db"


# MySQL 数据库配置：
# 1. 如需启用 MySQL，请先执行 database/railway_ticket.sql 创建数据库和初始数据。
# 2. 将 USE_MYSQL 改为 True。
# 3. 按实际情况填写 MYSQL_HOST、MYSQL_PORT、MYSQL_USER、MYSQL_PASSWORD、MYSQL_DATABASE。
#    如果 MySQL 账号没有密码，MYSQL_PASSWORD 可以留空字符串。
# 4. 如果 USE_MYSQL 为 False、MySQL 必填项没有填写完整，或启动时连接失败，系统会自动使用 SQLite。
USE_MYSQL = True
MYSQL_HOST = "127.0.0.1"
MYSQL_PORT = 3307
MYSQL_USER = "root"
MYSQL_PASSWORD = "chu1762187378"
MYSQL_DATABASE = "railway_ticket"
MYSQL_CHARSET = "utf8mb4"


def build_database_uri():
    """Return the configured database URI, falling back to SQLite for demos."""
    mysql_required_values = [
        MYSQL_HOST,
        MYSQL_PORT,
        MYSQL_USER,
        MYSQL_DATABASE,
    ]
    if USE_MYSQL and all(mysql_required_values):
        username = quote_plus(str(MYSQL_USER))
        password = quote_plus(str(MYSQL_PASSWORD or ""))
        auth = f"{username}:{password}" if password else username
        host = str(MYSQL_HOST)
        port = int(MYSQL_PORT)
        database = quote_plus(str(MYSQL_DATABASE))
        charset = quote_plus(str(MYSQL_CHARSET or "utf8mb4"))
        return f"mysql+pymysql://{auth}@{host}:{port}/{database}?charset={charset}"

    return SQLITE_DATABASE_URI


class Config:
    SECRET_KEY = os.getenv("SECRET_KEY", "soft-09-railway-ticket-secret")
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_DATABASE_URI = build_database_uri()
    SQLALCHEMY_ENGINE_OPTIONS = {"pool_pre_ping": True}
    if SQLALCHEMY_DATABASE_URI.startswith("mysql"):
        SQLALCHEMY_ENGINE_OPTIONS["pool_recycle"] = 280
