# SOFT_09 铁路售票系统

`SOFT_09` 是《软件新技术应用与创新创业开发实践》课程实践项目，使用 Flask 实现一个 B/S 架构的铁路售票系统。系统覆盖普通用户购票流程和管理员后台维护流程，默认使用 SQLite 便于本地演示，也支持切换到 MySQL。

## 项目状态

- 当前项目已完成基础运行环境配置，`.venv` 中已安装所需依赖。
- 默认 SQLite 数据库会在启动时自动创建并初始化演示数据。
- 每次启动都会刷新内置演示车次的库存日期、票价和余票，保证默认查询当天车票时有动态演示数据。
- 系统启动和跨天运行时会维护过期数据：过期已支付订单会更新为已过期，过期库存余票会清零。
- 已提供 MySQL 建库与初始化脚本：`database/railway_ticket.sql`。
- 已提供课程设计说明书和测试报告：`docs/`。

## 技术栈

- Python 3.10+
- Flask 3.0.3
- Flask-SQLAlchemy 3.1.1
- SQLAlchemy 2.x
- PyMySQL 1.1.1
- SQLite / MySQL
- Jinja2
- Bootstrap 5、HTML、CSS、JavaScript

## 目录结构

```text
SOFT_09/
├── app.py                         # Flask 应用入口
├── config.py                      # 系统配置和数据库连接配置
├── requirements.txt               # Python 依赖
├── database/
│   └── railway_ticket.sql         # MySQL 建库和初始化数据脚本
├── docs/
│   ├── 课程设计说明书.md
│   └── 测试用例和测试报告.md
├── models/                        # SQLAlchemy 数据模型
├── routes/                        # Flask 蓝图和路由
├── services/                      # 购票、退票、统计等业务逻辑
├── static/                        # CSS 和 JavaScript 静态资源
├── templates/                     # Jinja2 页面模板
└── utils/                         # 登录权限和初始化数据工具
```

## 快速启动

如果当前目录已经是 `SOFT_09`：

```bash
source .venv/bin/activate
python app.py
```

如果是首次从项目根目录启动：

```bash
cd SOFT_09
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python app.py
```

启动成功后访问：

```text
http://127.0.0.1:5000
```

默认运行方式使用 SQLite。数据库文件位于：

```text
instance/railway_ticket.db
```

系统启动时会自动刷新内置演示车次 `G101`、`D305` 的库存日期、票价和余票，便于随时演示当天车票查询。票价和余票会在合理范围内浮动，不再是完全固定的样本数据。

## 默认账号

| 角色 | 用户名 | 密码 |
| --- | --- | --- |
| 管理员 | `admin` | `admin123` |
| 普通用户 | `user` | `user123` |

## 主要功能

普通用户功能：

- 注册、登录、退出登录
- 修改个人信息
- 按出发站、到达站、出行日期查询车票
- 查看车次详情和经停站
- 提交购票订单并扣减余票
- 查看我的订单
- 查看订单详情，包括乘车人、车次、行程、经停站和订单状态
- 退票并恢复库存余票
- 可与管理员后台、其他普通用户在同一浏览器的不同标签页中并行使用

管理员功能：

- 查看后台首页统计
- 管理用户状态
- 管理车站、车次、经停站
- 管理座位类型和票务库存
- 查看和筛选订单
- 处理订单退票
- 查看售票统计
- 可与多个普通用户页面在同一浏览器的不同标签页中并行使用

并行登录说明：

- 管理员登录态保存在独立的 `admin_id` 中。
- 普通用户每次登录都会生成独立的 `user_session` 标识，并自动附加到用户页面链接中。
- 从 `http://127.0.0.1:5000/` 进入系统时只显示登录入口，不会清空其他已打开标签页的登录态。

## 数据库配置

数据库配置集中在 `config.py`。项目同时保留 SQLite 和 MySQL 两套配置：

- 默认 `USE_MYSQL = False`，使用 SQLite 本地演示。
- 需要 MySQL 时，将 `USE_MYSQL` 改为 `True`，并填写 MySQL 主机、端口、账号、密码和数据库名。
- 如果 MySQL 未启用、必填项没有填写完整，或启动时 MySQL 无法连接，系统会自动回退到 SQLite 本地演示。

### SQLite

不需要额外配置。保持 `config.py` 中的默认设置即可：

```python
USE_MYSQL = False
SQLITE_DATABASE_URI = "sqlite:///railway_ticket.db"
```

在 Flask 应用中，该相对路径会落到 `instance/railway_ticket.db`。

### MySQL

1. 创建数据库并导入初始化脚本：

```bash
mysql -u root -p < database/railway_ticket.sql
```

2. 修改 `config.py` 中的 MySQL 配置：

```python
USE_MYSQL = True
MYSQL_HOST = "127.0.0.1"
MYSQL_PORT = 3306
MYSQL_USER = "root"
MYSQL_PASSWORD = "你的MySQL密码"
MYSQL_DATABASE = "railway_ticket"
MYSQL_CHARSET = "utf8mb4"
```

3. 启动系统：

```bash
python app.py
```

## 配置项

| 配置项 | 默认值 | 说明 |
| --- | --- | --- |
| `SECRET_KEY` | `soft-09-railway-ticket-secret` | Flask session 加密密钥，可通过环境变量覆盖 |
| `USE_MYSQL` | `False` | 是否启用 MySQL |
| `SQLITE_DATABASE_URI` | `sqlite:///railway_ticket.db` | SQLite 本地演示数据库地址 |
| `MYSQL_HOST` | `127.0.0.1` | MySQL 主机 |
| `MYSQL_PORT` | `3306` | MySQL 端口 |
| `MYSQL_USER` | `root` | MySQL 用户名 |
| `MYSQL_PASSWORD` | 空字符串 | MySQL 密码 |
| `MYSQL_DATABASE` | `railway_ticket` | MySQL 数据库名 |
| `MYSQL_CHARSET` | `utf8mb4` | MySQL 字符集 |

生产或公开部署时应设置更安全的 `SECRET_KEY`，不要使用默认值。

## 验证方式

语法检查：

```bash
source .venv/bin/activate
python -m compileall app.py config.py models routes services utils
```

启动检查：

```bash
source .venv/bin/activate
python app.py
```

核心手工测试路径：

1. 使用 `user / user123` 登录。
2. 进入车票查询，查询当天车票。
3. 选择车票并提交购票。
4. 在我的订单中确认订单生成。
5. 点击退票，确认订单状态变为已退票且余票恢复。
6. 使用 `admin / admin123` 登录后台。
7. 检查用户、车站、车次、经停站、库存、订单、统计页面是否可访问。

运行期数据维护：

- 启动系统时会自动维护一次演示数据和过期数据。
- 系统跨天持续运行时，下一次页面请求会再次触发维护。
- 如果当前连接的是 MySQL，维护结果会直接写入 MySQL 的 `railway_ticket` 数据库；如果 MySQL 不可用并回退到 SQLite，则写入本地 SQLite 演示库。

详细测试用例见：

```text
docs/测试用例和测试报告.md
```

## 常见问题

### 端口 5000 被占用

可以在 `app.py` 中临时改端口：

```python
app.run(host="127.0.0.1", port=5001, debug=True)
```

### 页面样式加载不完整

页面使用 Bootstrap CDN。若处于离线环境或网络无法访问 CDN，功能仍可使用，但样式可能不完整。

### MySQL 默认账号无法登录

请确认导入的是当前版本的 `database/railway_ticket.sql`。该脚本中的 `admin/admin123` 和 `user/user123` 已使用 Werkzeug 可识别的密码哈希。

### 想重置 SQLite 演示数据

停止应用后删除 `instance/railway_ticket.db`，再次启动 `python app.py`，系统会自动重建表并写入演示数据。

## 说明和限制

- 当前系统适合作为课程设计和本地演示项目。
- 车票查询按车次始发站、终到站和日期筛选，暂未实现按中途经停站区间购票。
- 后台表单已覆盖基础增删改查，但生产级输入校验、CSRF 防护、权限细分和自动化测试仍可继续增强。
- Flask 当前以 `debug=True` 的开发服务器运行，不应直接用于生产部署。
