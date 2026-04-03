# DESIGN.md — 资管渠道销售管理系统

---

## 一、需求分析

### 1.1 场景理解

这是一个面向**资管公司渠道销售团队**的内部 Web 工具。核心用户是渠道销售人员，他们的日常工作围绕三件事展开：

1. **了解产品** — 快速获取在售基金的关键信息（净值、规模、状态），以便向客户推荐
2. **管理客户** — 维护客户档案、跟踪持仓关系、记录每次跟进
3. **看清全局** — 通过可视化 Dashboard 掌握业务全貌（AUM 分布、获客趋势、大客户排行）

我理解为：这是一个 **CRM + 产品信息中心 + BI Dashboard** 的融合工具。销售人员的核心痛点是信息分散——产品信息在一个系统、客户信息在另一个 Excel、跟进记录在微信聊天里。这个工具要把这些整合到一个界面中，让销售随时能回答两类问题：**"这个客户买了什么"** 和 **"这个产品被谁买了"**。

### 1.2 功能实现清单

| 模块 | 题目要求 | 实现情况 | 完成度 |
|------|---------|---------|--------|
| **产品货架** | 产品列表，支持按类型/状态筛选和搜索 | ✅ 表格列表、类型（6种）/状态（4种）下拉筛选、关键词搜索（400ms 防抖） | 完整 |
| | 产品详情查看方式 | ✅ 右侧 Drawer，含基本信息（Descriptions）+ 持有客户列表（Table） | 完整 |
| | 产品数据字段 | ✅ 名称、代码、类型、净值、净值日期、成立日期、成立规模、当前规模、基金经理、风险等级（R1-R5）、管理费率、产品描述 | 超出 |
| | 产品新增/编辑 | ⚠️ 后端 API 已实现（POST/PUT），但前端 UI 未做 | 后端完整，前端缺失 |
| **客户管理** | 客户列表与基本信息 | ✅ 表格列表、搜索、风险偏好筛选 | 完整 |
| | 客户关联产品（持仓关系） | ✅ 客户详情页展示持仓表格（产品名/金额/份额/日期/状态） | 完整 |
| | 客户跟进记录查看和新增 | ✅ Timeline 组件展示跟进历史 + Modal 表单新增跟进 | 完整 |
| | 客户编辑/删除 | ⚠️ 后端有 POST（创建），前端未做编辑/删除 UI | 部分 |
| **数据概览** | 至少两个有意义的图表 | ✅ 实现了 **8 个图表** + 5 张 KPI 卡片 | 远超要求 |
| **AI Agent** | 与业务系统深度结合 | ✅ LangGraph ReAct Agent + 8 个业务工具 + SSE 流式 + 规则引擎兜底 | 深度集成 |
| **全栈** | 加分项 | ✅ FastAPI + PostgreSQL + JWT 认证 + RBAC 权限 | 完整 |
| **数据量** | ≥8 产品 + ≥8 客户 | ✅ 25 个产品 + 30 个客户 + 120+ 持仓 + 60+ 跟进记录 | 远超要求 |
| **异步数据** | 模拟异步请求 | ✅ 真实后端 API（FastAPI + PostgreSQL），非 import 数据 | 完整 |

### 1.3 Dashboard 图表设计思路

题目要求"什么数据对销售团队最有价值"，我选择了以下 8 个可视化：

| 图表 | 类型 | 为什么对销售有价值 |
|------|------|-------------------|
| 产品净值走势（近18月） | 多折线图（Line） | 销售向客户推荐产品时，需要展示历史业绩走势 |
| AUM 规模趋势 | 面积图（Area） | 管理层看整体规模增长/缩水趋势，评估业务健康度 |
| AUM 按产品类型分布 | 环形饼图（Pie） | 了解公司资产结构，发现某类产品是否过于集中 |
| 产品状态分布 | 环形饼图（Pie） | 快速看到"募集中"有几个、"已清盘"有几个 |
| Top 5 客户持仓排行 | 条形图（Bar） | 识别大客户，这是销售最核心的关注点 |
| 客户渠道分布 | 环形饼图（Pie） | 评估各渠道获客效率，指导渠道投入策略 |
| 月度新增客户趋势 | 面积图（Area） | 跟踪获客节奏，发现增长或下滑趋势 |
| 客户风险偏好分布 | 环形饼图（Pie） | 了解客户群体的风险画像，指导产品推荐策略 |

### 1.4 未完成但认为重要的

| 优先级 | 功能 | 原因 |
|--------|------|------|
| P0 | 产品/客户的前端 CRUD 完整表单 | 后端 API 已有，但前端只做了查看，缺少新建/编辑的完整表单 |
| P0 | Agent 辅助录入 | 题目明确列出的加分方向。用自然语言描述跟进内容，Agent 自动解析并填充表单字段 |
| P1 | 自然语言驱动 Dashboard | 题目列出的加分方向。用户描述需求，Agent 动态生成图表 |
| P1 | 产品净值走势独立图（产品详情内） | 目前净值走势只在 Dashboard 的综合折线图中，产品详情 Drawer 里缺少独立走势图 |
| P1 | 批量导入客户/持仓 | 真实场景中销售不可能一个个手动录入，需要 Excel 导入 |
| P2 | 自动化测试 | 无单元测试和 E2E 测试，真实项目中是必须的 |
| P2 | 通知/提醒系统 | 跟进到期提醒、产品状态变更通知 |

**如果再给 2 天**，我会优先做：
1. **前端 CRUD 完整表单**（产品/客户的新建和编辑）— 这是功能完整度的基本要求
2. **Agent 辅助录入** — 与业务系统的更深层集成，体现 Agent 价值
3. **产品详情内的净值走势图** — 数据已有（NavHistory），只需前端展示

---

## 二、技术选型

### 2.1 前端

| 技术 | 选择 | 为什么选它 | 为什么不选替代方案 |
|------|------|----------|-------------------|
| 构建工具 | **Vite 8** | 原生 ESM，HMR 毫秒级，零配置 TypeScript 支持 | CRA 已停止维护；Webpack 配置复杂 |
| UI 框架 | **React 19 + TypeScript** | 题目要求 React；TS 提供类型安全和 IDE 智能提示 | — |
| 状态管理 | **Zustand 5** | ~1KB，API 极简（`create` 一个函数即可），适合中小项目 | Redux Toolkit 对于此规模过重；Jotai 更适合原子化状态 |
| 组件库 | **Ant Design 5** | 金融后台标配：Table（内置筛选/排序/分页）、Descriptions、Timeline、Form 等完美契合此场景 | Shadcn/UI + Tailwind 更适合面向消费者的现代 UI，对数据密集型后台开发效率低 |
| 路由 | **React Router v7** | 成熟稳定的 SPA 路由，声明式配置 | — |
| HTTP | **Axios** | 全局拦截器统一处理 401 跳转和错误 toast；Agent 聊天流式用原生 fetch | — |
| 图表 | **@ant-design/charts** | 基于 AntV G2，与 antd 风格一致，开箱即用 | ECharts 功能更强但与 antd 风格不统一 |
| Markdown | **react-markdown** | Agent 回复需要渲染 markdown 表格和格式化文本 | — |

**为什么不用 Next.js？** 这是内部工具，不需要 SEO/SSR；已有独立 Python 后端（FastAPI + LangChain），引入 Next.js 只会增加架构复杂度。Vite SPA 是最简洁的选择。

**注意事项：** 项目安装了 `@tanstack/react-query` 并在 App.tsx 中配置了 `QueryClientProvider`，但实际各页面数据获取使用的是 `useEffect` + Service 或 Zustand Store，React Query 未被实际使用。这是一个遗留问题——最初计划迁移到 React Query 但未完成。

### 2.2 后端

| 技术 | 选择 | 为什么选它 |
|------|------|----------|
| Web 框架 | **FastAPI** | 异步高性能，自动 OpenAPI 文档，Pydantic 数据校验 |
| ORM | **SQLAlchemy 2.0 (async)** | Python 生态最成熟的 ORM，完整的异步支持 |
| 数据库 | **PostgreSQL** | 关系型数据天然适合产品-客户-持仓的多对多关系；ARRAY 类型存客户标签 |
| Agent 框架 | **LangChain + LangGraph** | Tool Calling 机制与业务系统深度集成；LangGraph 的 ReAct 模式适合多步推理 |
| 流式响应 | **SSE (sse-starlette)** | 比 WebSocket 更简单，适合 Agent 单向推送回复 |
| 认证 | **JWT (python-jose)** | 无状态，前后端分离友好 |
| 密码 | **bcrypt** | 直接使用 bcrypt 库而非 passlib（后者在 Python 3.14 有兼容问题） |

### 2.3 架构图

```
┌─────────────────────────────────────────────────┐
│               Frontend (Vite SPA)               │
│   React 19 + TypeScript + Ant Design + Zustand  │
│  ┌──────────┐ ┌──────────┐ ┌────────────────┐  │
│  │Dashboard │ │Products  │ │   Customers    │  │
│  │(8 Charts)│ │(Table +  │ │ (Detail+CRUD   │  │
│  │          │ │ Drawer)  │ │  +Timeline)    │  │
│  └──────────┘ └──────────┘ └────────────────┘  │
│  ┌──────────────────────────────────────────┐   │
│  │   Agent Chat Panel (SSE + Markdown)      │   │
│  └──────────────────────────────────────────┘   │
│  ┌──────────────────────────────────────────┐   │
│  │   Auth (Login + JWT + RBAC Guard)        │   │
│  └──────────────────────────────────────────┘   │
└─────────────────┬───────────────────────────────┘
                  │ Axios (REST) / fetch (SSE)
┌─────────────────▼───────────────────────────────┐
│               Backend (FastAPI)                  │
│  ┌────────────────────┐ ┌────────────────────┐  │
│  │    REST API         │ │  Agent (LangGraph  │  │
│  │  /auth (JWT)        │ │  ReAct + 8 Tools)  │  │
│  │  /products (CRUD)   │ │                    │  │
│  │  /customers (CRUD)  │ │  → query_products  │  │
│  │  /dashboard (stats) │ │  → query_customer  │  │
│  │  /users (admin)     │ │  → holdings/holders│  │
│  │                     │ │  → business_summary│  │
│  │                     │ │  → analyze/estimate│  │
│  │                     │ │  → suggest_actions │  │
│  └────────┬────────────┘ └────────┬───────────┘  │
│           │  SQLAlchemy 2.0 async │              │
│  ┌────────▼───────────────────────▼───────────┐  │
│  │             PostgreSQL                     │  │
│  │  roles | users | products | nav_history |  │  │
│  │  customers | holdings | follow_ups         │  │
│  └────────────────────────────────────────────┘  │
└──────────────────────────────────────────────────┘
```

### 2.4 数据建模

七张表（含 RBAC 两张）：

**核心业务表：**
- **products** — 基金产品（25条）：名称、代码、6种类型、4种状态、净值、规模、风险等级（R1-R5）、基金经理、管理费率
- **customers** — 客户（30条）：姓名、公司、职位、风险偏好、总资产、渠道来源、负责销售、标签（PostgreSQL ARRAY）
- **holdings** — 持仓关系（120+条）：多对多，含份额、金额、购买日期、持仓状态（持有中/已赎回/部分赎回）
- **follow_ups** — 跟进记录（60+条）：联系方式（电话/会议/微信/邮件/拜访）、内容、日期、下一步计划、可选关联产品
- **nav_history** — 净值历史（600+条）：每个运作中产品 18 个月的半月度净值数据

**RBAC 表：**
- **roles** — 角色（admin / channel_sales），含 permissions 数组和 menu_keys 数组
- **users** — 用户，关联角色

关键设计决策：
- `holdings` 表使用 `UNIQUE(customer_id, product_id)` 约束，一个客户对一个产品只有一条持仓记录
- `follow_ups` 的 `product_id` 可为空，允许记录与具体产品无关的跟进
- `customers.tags` 使用 PostgreSQL `ARRAY(String)` 类型，支持多标签灵活查询
- `nav_history` 通过算法生成 18 个月的逼真净值走势（根据产品类型设置不同波动率和漂移率）
- 客户 `created_at` 有意分散到过去 18 个月，以支撑"月度新增客户趋势"图表

### 2.5 前端目录结构

```
src/
  main.tsx                        # 入口
  App.tsx                         # Provider 组装、路由、认证守卫
  index.css                       # 全局样式、动画、Ant Design 覆盖
  pages/
    Dashboard/index.tsx           # 数据概览（5 KPI + 8 图表）
    Products/index.tsx            # 产品列表（筛选/搜索/分页）
    Products/ProductDetail.tsx    # 产品详情 Drawer
    Customers/index.tsx           # 客户列表
    Customers/CustomerDetail.tsx  # 客户详情（信息+持仓+跟进Timeline+新增跟进）
    UserManagement/index.tsx      # 用户管理（仅admin可见）
    Login/index.tsx               # 登录页
  components/
    Layout/AppLayout.tsx          # 侧边栏 + Header + 页面容器
    AgentChat/AgentChat.tsx       # AI 助手聊天面板
    Skeleton/index.tsx            # 骨架屏组件
  services/                       # API 调用层（Axios 封装）
    api.ts                        # Axios 实例 + 拦截器
    authService.ts / productService.ts / customerService.ts / dashboardService.ts / agentService.ts
  stores/                         # Zustand 状态管理
    authStore.ts / productStore.ts / customerStore.ts / agentStore.ts
  types/index.ts                  # 全部 TypeScript 类型定义 + 中文标签映射
  hooks/useDebounce.ts            # 防抖 Hook
```

---

## 三、AI 协作日志

### Prompt 1：整体架构设计

**Prompt：**
> 帮我做个全面分析，搭建和设计软件架构，初步想法是前端 react+Zustand，组件库不知道你推荐用哪个，后端用 python+fastapi+langchain 智能体+PostgreSQL 数据库，这些技术选型有问题吗？是否需要升级到 nextjs，如何设置数据结构来完成业务

**AI 输出：**
AI 生成了完整的架构方案，包括 ER 关系图、数据表 DDL、API 端点设计、前端目录结构、组件拆分方案。推荐了 Ant Design 作为组件库，明确了不需要 Next.js 的理由（内部工具不需要 SSR/SEO，已有独立后端）。

**我的采纳/修改：**
- ✅ 采纳了 Ant Design 推荐（与金融后台场景非常匹配）
- ✅ 采纳了不用 Next.js 的建议（确实没必要）
- ✅ 采纳了数据模型设计，但调整了部分字段命名使其更符合中文业务语义
- ✏️ 修改了 Agent 架构：AI 建议了纯 LangChain Tool Calling，我增加了规则引擎兜底方案，确保无 API Key 时也能运行基本查询功能

### Prompt 2：Mock 数据设计

**Prompt：**
> 请设计金融行业真实感的 Mock 数据，包含至少 10 个基金产品和 10 个客户，要有合理的持仓关系和跟进记录。产品名称要像真实基金，客户要有不同的公司/职位/风险偏好分布

**AI 输出：**
AI 生成了完整的 seed.py 脚本，包含 25 个产品（稳健增长一号、科技先锋混合、价值精选股票等）、30 个客户画像（覆盖中信/平安/阿里/华为/退休客户等不同背景）、交叉持仓关系、多种联系方式的跟进记录。还生成了 NAV 历史数据的算法，根据产品类型（债券低波动、股票高波动）生成不同特征的净值曲线。

**我的采纳/修改：**
- ✅ 基本采纳，数据质量很高，专业术语准确
- ✏️ 调整了客户的 `created_at` 时间分布，使其分散到过去 18 个月，以支撑"月度新增客户"图表
- ✏️ 增加了持仓关系的覆盖面，确保每个客户至少持有 2-3 个产品
- ✏️ 增加了跟进记录中的产品关联（`product_id`），让数据更有交叉查询价值

### AI 帮到最多的地方

- **脚手架搭建**：项目结构、配置文件（Vite、ESLint、TypeScript）、依赖清单一次性生成，省去大量查文档时间
- **Mock 数据设计**：金融行业的专业术语（净值、AUM、R1-R5风险等级）和数据结构，AI 生成的质量很高且自洽
- **重复性代码**：CRUD API 路由、Pydantic Schema、TypeScript 类型定义、Ant Design 表格列配置等模式化代码
- **Agent 工具函数**：SQL 查询构建和结果格式化，AI 能快速生成 8 个工具函数的骨架

### AI 帮不上忙的地方

- **业务判断**：选哪些图表对销售最有价值、Agent 工具的优先级排序——这些需要对业务场景的理解
- **调试**：中文编码问题（Python 文件中的中文引号导致 SyntaxError）、PowerShell 环境差异、bcrypt/passlib 在 Python 3.14 的兼容问题等，AI 无法直接感知运行环境
- **权衡取舍**：4 天时间有限，哪些功能先做哪些后做，需要工程判断力而非代码生成能力
- **细节打磨**：动画时序、颜色搭配、信息层级的微调，需要人的审美判断

---

## 四、自我复盘

### 4.1 已知但来不及修的问题

| # | 问题 | 严重程度 | 说明 |
|---|------|---------|------|
| 1 | **客户子资源缺少销售隔离** | 中 | 客户列表和详情做了销售人员隔离（非 admin 只能看自己的客户），但 `/customers/{id}/holdings` 和 `/customers/{id}/follow-ups` 未做同样的检查，存在 IDOR 风险 |
| 2 | **Agent 无行级权限** | 中 | Agent 工具函数直接查询全局数据库，不受销售隔离限制。销售人员通过 Agent 可以查到不属于自己的客户信息 |

### 4.2 如果是真实企业项目

- **完善 RBAC 权限执行**：在每个 API 端点用 `require_permission("products:edit")` 装饰器，而非只检查 JWT 身份。Agent 工具也需要注入当前用户上下文做行级过滤
- **用 Alembic 管理数据库迁移**：而非 `drop_all` / `create_all`，保证数据安全
- **引入 Redis**：缓存 Dashboard 聚合查询结果（这些统计数据不需要实时计算），降低数据库压力
- **代码分割和懒加载**：`React.lazy` + `Suspense` 拆分各页面，降低首屏加载时间
- **CI/CD**：GitHub Actions 自动运行测试、构建、部署
- **日志和监控**：Sentry 错误追踪 + 结构化日志 + 性能指标
- **数据导入导出**：Excel 批量导入客户/持仓，报表导出
- **WebSocket 替代 SSE**：Agent 聊天用 WebSocket 支持双向通信（如用户中断生成）

---
