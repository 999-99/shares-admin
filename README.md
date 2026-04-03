# 资管渠道销售管理系统

面向资管公司渠道销售团队的内部 Web 工具，集成了 CRM、产品信息中心和 BI Dashboard 功能。

## 功能特性

### 产品货架
- 产品列表展示，支持按类型（6种）/状态（4种）下拉筛选
- 关键词搜索（400ms 防抖优化）
- 产品详情 Drawer 展示：基本信息 + 持有客户列表

### 客户管理
- 客户列表与搜索，支持风险偏好筛选
- 客户详情页：基本信息 + 持仓表格 + 跟进历史 Timeline
- 跟进记录新增（Modal 表单）

### 数据概览 Dashboard
- 5 张 KPI 卡片：总 AUM、客户数、产品数、平均持仓、本月新增客户
- 8 个可视化图表：
  - 产品净值走势（近18月多折线图）
  - AUM 规模趋势（面积图）
  - AUM 按产品类型分布（环形饼图）
  - 产品状态分布（环形饼图）
  - Top 5 客户持仓排行（条形图）
  - 客户渠道分布（环形饼图）
  - 月度新增客户趋势（面积图）
  - 客户风险偏好分布（环形饼图）

### AI 智能助手
- LangGraph ReAct Agent + 8 个业务工具
- SSE 流式输出 + Markdown 渲染
- 支持自然语言查询产品、客户、持仓等信息
- 规则引擎兜底（无 API Key 时仍可运行基本查询）

### 用户认证与权限
- JWT 身份认证
- RBAC 角色权限控制（admin / channel_sales）
- 销售数据隔离（非 admin 只能查看自己的客户）

## 技术栈

### 前端
| 技术 | 说明 |
|------|------|
| React 19 + TypeScript | UI 框架 |
| Vite 8 | 构建工具 |
| Ant Design 5 | 组件库 |
| Zustand 5 | 状态管理 |
| React Router v7 | 路由 |
| Axios | HTTP 客户端 |
| @ant-design/charts | 图表库 |
| react-markdown | Markdown 渲染 |

### 后端
| 技术 | 说明 |
|------|------|
| FastAPI | Web 框架 |
| SQLAlchemy 2.0 (async) | ORM |
| PostgreSQL | 数据库 |
| LangChain + LangGraph | AI Agent 框架 |
| sse-starlette | SSE 流式响应 |
| python-jose | JWT 认证 |
| bcrypt | 密码加密 |

## 项目结构

```
shares-admin/
├── frontend/                 # 前端项目
│   ├── src/
│   │   ├── pages/           # 页面组件
│   │   │   ├── Dashboard/   # 数据概览
│   │   │   ├── Products/    # 产品管理
│   │   │   ├── Customers/   # 客户管理
│   │   │   ├── UserManagement/ # 用户管理
│   │   │   └── Login/       # 登录页
│   │   ├── components/      # 公共组件
│   │   │   ├── Layout/      # 布局组件
│   │   │   ├── AgentChat/   # AI 助手
│   │   │   └── Skeleton/    # 骨架屏
│   │   ├── services/        # API 服务
│   │   ├── stores/          # Zustand 状态
│   │   ├── types/           # TypeScript 类型
│   │   └── hooks/           # 自定义 Hooks
│   ├── public/
│   ├── package.json
│   └── vite.config.ts
│
├── backend/                  # 后端项目
│   ├── app/
│   │   ├── api/             # API 路由
│   │   │   ├── auth.py      # 认证接口
│   │   │   ├── products.py  # 产品接口
│   │   │   ├── customers.py # 客户接口
│   │   │   ├── dashboard.py # 统计接口
│   │   │   ├── users.py     # 用户管理
│   │   │   └── agent.py     # AI Agent 接口
│   │   ├── models/          # 数据模型
│   │   ├── schemas/         # Pydantic Schema
│   │   ├── agent/           # LangGraph Agent
│   │   │   ├── agent.py     # Agent 主逻辑
│   │   │   └── tools.py     # 业务工具函数
│   │   ├── main.py          # 应用入口
│   │   ├── config.py        # 配置
│   │   ├── database.py      # 数据库连接
│   │   └── seed.py          # Mock 数据生成
│   ├── tests/               # 测试文件
│   ├── requirements.txt
│   └── Dockerfile
│
└── DESIGN.md                 # 设计文档
```

## 快速开始

### 环境要求
- Node.js >= 18
- Python >= 3.11
- PostgreSQL >= 14

### 后端启动

```bash
# 进入后端目录
cd backend

# 创建虚拟环境
python -m venv .venv
source .venv/bin/activate  # Linux/Mac
# .venv\Scripts\activate   # Windows

# 安装依赖
pip install -r requirements.txt

# 配置环境变量
cp .env.example .env
# 编辑 .env 设置数据库连接和 OPENAI_API_KEY

# 初始化数据库并生成 Mock 数据
python -c "from app.seed import seed_database; seed_database()"

# 启动服务
uvicorn app.main:app --reload --port 8000
```

### 前端启动

```bash
# 进入前端目录
cd frontend

# 安装依赖
npm install

# 启动开发服务器
npm run dev
```

访问 http://localhost:5173 进入系统。

### 默认账号

| 角色 | 用户名 | 密码 |
|------|--------|------|
| 管理员 | admin | admin123 |
| 销售人员 | sales1 | sales123 |

## API 文档

启动后端后访问：
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

### 主要接口

| 方法 | 路径 | 说明 |
|------|------|------|
| POST | /auth/login | 用户登录 |
| GET | /products | 产品列表 |
| GET | /products/{id} | 产品详情 |
| GET | /products/{id}/holders | 产品持有客户 |
| GET | /customers | 客户列表 |
| GET | /customers/{id} | 客户详情 |
| GET | /customers/{id}/holdings | 客户持仓 |
| GET | /customers/{id}/follow-ups | 客户跟进记录 |
| POST | /customers/{id}/follow-ups | 新增跟进 |
| GET | /dashboard/stats | Dashboard 统计数据 |
| POST | /agent/chat | AI Agent 对话 (SSE) |

## 部署说明

### Docker 部署

```bash
# 后端
cd backend
docker build -t shares-admin-backend .
docker run -p 8000:8000 -e DATABASE_URL=xxx shares-admin-backend

# 前端
cd frontend
npm run build
# 将 dist 目录部署到任意静态服务器
```

### 环境变量

| 变量名 | 说明 | 必填 |
|--------|------|------|
| DATABASE_URL | PostgreSQL 连接字符串 | 是 |
| SECRET_KEY | JWT 签名密钥 | 是 |
| OPENAI_API_KEY | OpenAI API Key | 否（无则使用规则引擎） |
| OPENAI_BASE_URL | OpenAI API Base URL | 否 |

## 测试说明

### 前端测试

```bash
cd frontend
npm run test
```

覆盖内容：
- Zustand Store 权限逻辑测试
- useDebounce Hook 测试
- 类型标签映射测试

### 后端测试

```bash
cd backend
pytest
```

覆盖内容：
- 密码哈希/验证单元测试
- 全 API 端点集成测试

## 数据模型

| 表名 | 说明 | 数据量 |
|------|------|--------|
| roles | 角色（权限配置） | 2 |
| users | 用户账号 | 3 |
| products | 基金产品 | 25 |
| customers | 客户信息 | 30 |
| holdings | 持仓关系 | 120+ |
| follow_ups | 跟进记录 | 60+ |
| nav_history | 净值历史 | 600+ |

## 许可证

MIT License
