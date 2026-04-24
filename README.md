# 📚 英语翻译学习平台

一个 **AI 驱动的智能翻译学习网站**，支持中译英/英译中双向练习，AI 智能生成题目和多维度点评，基于 ELO 评分系统的难度自适应调整。

---

## ✨ 核心功能

### 1. 🔐 用户系统
- **邮箱注册/登录**：支持标准邮箱认证流程
- **JWT 令牌认证**：无状态的安全认证机制，支持访问令牌和刷新令牌
- **个人资料管理**：可编辑昵称、手机号、个人简介
- **密码修改**：安全的密码修改功能
- **API 配额管理**：控制用户每日 AI 调用次数

### 2. 📝 翻译练习
- **双向翻译**：支持中译英和英译中两种模式
- **多主题选择**：
  - 日常对话
  - 商务沟通
  - 科技
  - 旅游
  - 学术
  - 文学
- **难度分级**：初级、中级、高级三个难度级别
- **AI 智能出题**：基于 GPT 模型生成高质量练习题
- **批量练习**：一次生成 5-20 道题目进行连续练习

### 3. 🤖 AI 智能评测
- **多维度评分**：
  - **准确性**（40分）：翻译是否准确传达原文意思
  - **地道性**（30分）：表达是否自然、符合目标语言习惯
  - **语法**（20分）：语法是否正确
  - **词汇**（10分）：用词是否恰当、丰富
- **详细点评**：AI 生成的详细反馈，支持 HTML 富文本格式
- **改进建议**：针对翻译问题给出具体的改进方向

### 4. 🎯 难度自适应系统
- **ELO 评分算法**：基于国际象棋 ELO 评分系统的能力评估
- **动态难度调整**：
  - 连续高分 → 提升难度
  - 连续低分 → 降低难度
  - 保持适当挑战，避免过于简单或困难
- **定级测试**：首次使用时通过 15 道混合难度题目确定初始水平
- **能力等级**：
  - 初级（ELO < 1000）
  - 中级（ELO 1000-1599）
  - 高级（ELO ≥ 1600）

### 5. 📊 学习统计
- **统计概览**：总做题数、正确率、当前等级、连续学习天数、ELO 分数
- **学习历史**：按日期查看答题记录和得分情况
- **能力成长曲线**：可视化展示学习进度和能力提升趋势
- **薄弱点分析**：识别用户在哪些主题或技能上需要加强
- **各主题正确率**：按主题分类统计正确率

---

## 🏗️ 技术架构

### 前端技术栈
| 技术 | 版本 | 用途 |
|------|------|------|
| Vue | 3.x | 前端框架 |
| Vite | 5.x | 构建工具 |
| Pinia | 2.x | 状态管理 |
| Vue Router | 4.x | 路由管理 |
| Element Plus | 2.x | UI 组件库 |
| Tailwind CSS | 3.x | CSS 框架 |
| Chart.js | 4.x | 图表库 |
| Axios | 1.x | HTTP 客户端 |

### 后端技术栈
| 技术 | 版本 | 用途 |
|------|------|------|
| FastAPI | 0.109+ | Web 框架 |
| SQLAlchemy | 2.0+ | ORM 框架 |
| Pydantic | 2.x | 数据验证 |
| python-jose | 3.x | JWT 处理 |
| passlib | 1.7.x | 密码哈希 |
| OpenAI | 1.x | AI API 客户端 |
| SQLite | - | 开发数据库 |

### 部署架构
- **开发环境**：前后端分离，分别运行在 3000 和 8000 端口
- **生产环境**：Docker 容器化 + Nginx 反向代理

---

## 📁 项目结构

```
english-learning/
├── frontend/                    # Vue 3 前端应用
│   ├── src/
│   │   ├── api/                # API 调用封装
│   │   │   ├── axios.js        # Axios 实例配置
│   │   │   ├── auth.js         # 认证相关 API
│   │   │   ├── questions.js    # 题目相关 API
│   │   │   ├── evaluation.js   # 评测相关 API
│   │   │   └── stats.js        # 统计相关 API
│   │   ├── views/              # 页面视图
│   │   │   ├── HomeView.vue         # 首页
│   │   │   ├── LoginView.vue        # 登录页
│   │   │   ├── RegisterView.vue     # 注册页
│   │   │   ├── PracticeView.vue     # 练习页
│   │   │   ├── LevelTestView.vue    # 定级测试页
│   │   │   ├── HistoryView.vue      # 历史记录页
│   │   │   ├── StatsView.vue        # 统计页
│   │   │   └── ProfileView.vue      # 个人资料页
│   │   ├── stores/             # Pinia 状态管理
│   │   │   ├── user.js         # 用户状态
│   │   │   └── practice.js     # 练习状态
│   │   ├── router/             # 路由配置
│   │   │   └── index.js
│   │   ├── App.vue             # 根组件
│   │   ├── main.js             # 入口文件
│   │   └── style.css           # 全局样式
│   ├── tests/                  # 测试文件
│   ├── public/                 # 静态资源
│   ├── index.html              # HTML 入口
│   ├── package.json
│   ├── vite.config.js          # Vite 配置
│   ├── tailwind.config.js      # Tailwind 配置
│   └── Dockerfile
│
├── backend/                     # FastAPI 后端应用
│   ├── app/
│   │   ├── api/               # API 路由
│   │   │   ├── __init__.py
│   │   │   ├── auth.py         # 认证 API
│   │   │   ├── questions.py    # 题目 API
│   │   │   ├── evaluation.py   # 评测 API
│   │   │   └── stats.py        # 统计 API
│   │   ├── auth/              # 认证模块
│   │   │   ├── __init__.py
│   │   │   └── auth.py         # JWT 认证逻辑
│   │   ├── core/              # 核心模块
│   │   │   ├── __init__.py
│   │   │   ├── config.py       # 配置管理
│   │   │   └── exceptions.py   # 异常处理
│   │   ├── db/                # 数据库模块
│   │   │   ├── __init__.py
│   │   │   └── database.py     # 数据库连接
│   │   ├── models/            # 数据库模型
│   │   │   ├── __init__.py
│   │   │   ├── user.py         # 用户模型
│   │   │   └── question.py     # 题目/答题模型
│   │   ├── schemas/           # Pydantic 模型
│   │   │   ├── __init__.py
│   │   │   ├── user.py         # 用户数据模型
│   │   │   ├── question.py     # 题目数据模型
│   │   │   └── stats.py        # 统计数据模型
│   │   ├── services/          # 业务服务
│   │   │   ├── __init__.py
│   │   │   ├── ai_service.py   # AI 服务
│   │   │   └── difficulty_service.py  # 难度自适应服务
│   │   ├── __init__.py
│   │   └── main.py            # 应用入口
│   ├── tests/                  # 测试文件
│   ├── .env.example            # 环境变量示例
│   ├── requirements.txt        # Python 依赖
│   └── Dockerfile
│
├── docker-compose.yml          # Docker 编排
├── nginx.conf                  # Nginx 配置
├── CLAUDE.md                   # 开发说明
└── README.md                   # 本文档
```

---

## 🚀 快速开始

### 方式一：本地开发环境（推荐）

#### 1. 环境准备

确保你的系统已安装：

| 软件 | 版本要求 | 安装方式 |
|------|----------|----------|
| Python | 3.11+ | 从 [python.org](https://www.python.org/) 下载安装 |
| Node.js | 18+ | 从 [nodejs.org](https://nodejs.org/) 下载安装 |

验证安装：
```bash
python --version   # 应显示 Python 3.11.x 或更高
node --version     # 应显示 v18.x.x 或更高
```

#### 2. 后端配置

**步骤 1：进入后端目录**
```bash
cd backend
```

**步骤 2：创建虚拟环境（可选但推荐）**

Windows:
```bash
python -m venv venv
.\venv\Scripts\activate
```

Linux/Mac:
```bash
python3 -m venv venv
source venv/bin/activate
```

**步骤 3：安装依赖**
```bash
pip install -r requirements.txt
```

**步骤 4：配置环境变量**
```bash
copy .env.example .env
```

编辑 `.env` 文件：
```env
# 应用配置
SECRET_KEY=your-super-secret-key-at-least-32-chars-long
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=7

# 数据库配置（默认 SQLite，无需修改）
DATABASE_URL=sqlite+aiosqlite:///./english_learning.db

# OpenAI API 配置（可选，不配置则使用模拟数据）
OPENAI_API_KEY=sk-your-openai-api-key-here
OPENAI_MODEL=gpt-3.5-turbo

# CORS 配置
CORS_ORIGINS=http://localhost:3000,http://localhost:5173
```

**重要说明：**
- 如果没有 OpenAI API Key，程序会自动使用模拟数据进行测试
- 模拟数据包含预设的题目和评测结果，完全可以正常使用所有功能
- 如需真实 AI 体验，请在 [OpenAI 官网](https://platform.openai.com/) 获取 API Key

#### 3. 前端配置

**步骤 1：进入前端目录（新开一个终端）**
```bash
cd frontend
```

**步骤 2：安装依赖**
```bash
npm install
```

**步骤 3：配置环境变量（可选）**

如果需要修改后端 API 地址，创建 `.env.local` 文件：
```env
VITE_API_BASE_URL=http://localhost:8000/api
```

#### 4. 启动服务

**启动后端服务：**
```bash
cd backend
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

看到以下输出表示成功：
```
INFO:     Started server process [12345]
INFO:     Waiting for application startup.
INFO:     Database engine created: sqlite+aiosqlite:///./english_learning.db
INFO:     Database tables initialized successfully
INFO:     Application startup complete.
INFO:     Uvicorn running on http://0.0.0.0:8000 (Press CTRL+C to quit)
```

**启动前端服务（新开一个终端）：**
```bash
cd frontend
npm run dev
```

看到以下输出表示成功：
```
  VITE v5.2.8  ready in 300 ms

  ➜  Local:   http://localhost:3000/
  ➜  Network: use --host to expose
  ➜  press h + enter to show help
```

#### 5. 访问应用

| 服务 | 地址 | 说明 |
|------|------|------|
| 前端界面 | http://localhost:3000 | 用户交互界面 |
| 后端 API | http://localhost:8000 | API 服务 |
| API 文档 | http://localhost:8000/docs | Swagger 在线文档 |
| 备用 API 文档 | http://localhost:8000/redoc | ReDoc 文档 |

---

### 方式二：Docker 部署

#### 1. 环境准备
确保已安装 Docker 和 Docker Compose。

#### 2. 配置环境变量
在项目根目录创建 `.env` 文件：
```env
SECRET_KEY=your-docker-secret-key
OPENAI_API_KEY=sk-your-openai-api-key-here
```

#### 3. 构建并启动
```bash
docker-compose up -d --build
```

#### 4. 访问应用
- 前端：http://localhost
- 后端 API：http://localhost:8000

#### 5. 停止服务
```bash
docker-compose down
```

---

## 🧪 完整测试用例流程

### 测试场景：新用户从注册到完成一次翻译练习

#### 前置条件
- 后端服务运行在 http://localhost:8000
- 前端服务运行在 http://localhost:3000
- 浏览器已打开

---

### 步骤 1：用户注册

**操作步骤：**
1. 打开浏览器访问 http://localhost:3000
2. 点击右上角「立即开始」或「注册」按钮
3. 在注册页面填写以下信息：
   - 邮箱：`test@example.com`
   - 密码：`123456`
   - 确认密码：`123456`
4. 点击「注册」按钮

**预期结果：**
- 显示「注册成功」提示
- 自动跳转到登录页面

**API 调用验证（可选）：**

使用 curl 测试：
```bash
curl -X POST "http://localhost:8000/api/auth/register" ^
  -H "Content-Type: application/json" ^
  -d "{\"email\":\"test2@example.com\",\"password\":\"123456\",\"confirm_password\":\"123456\"}"
```

预期响应：
```json
{
  "message": "注册成功",
  "user_id": 2
}
```

---

### 步骤 2：用户登录

**操作步骤：**
1. 在登录页面填写：
   - 邮箱：`test@example.com`
   - 密码：`123456`
2. 点击「登录」按钮

**预期结果：**
- 显示「登录成功」提示
- 跳转到首页
- 右上角显示用户头像（显示邮箱首字母「T」）
- 导航栏显示「翻译练习」、「定级测试」、「我的记录」等菜单

**API 调用验证：**

```bash
curl -X POST "http://localhost:8000/api/auth/login" ^
  -H "Content-Type: application/json" ^
  -d "{\"email\":\"test@example.com\",\"password\":\"123456\"}"
```

预期响应：
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer"
}
```

---

### 步骤 3：获取用户信息

**操作步骤：**
1. 登录成功后，点击右上角用户头像
2. 选择「个人资料」

**预期结果：**
- 显示用户邮箱：`test@example.com`
- 显示当前等级：`初级`
- 显示总做题数：`0`
- 显示正确率：`0%`
- 显示 API 配额：`已使用 0 / 100`

**API 调用验证：**

```bash
# 先用登录获取的 access_token
set TOKEN=你的实际token

curl -X GET "http://localhost:8000/api/auth/profile" ^
  -H "Authorization: Bearer %TOKEN%"
```

预期响应：
```json
{
  "id": 1,
  "email": "test@example.com",
  "nickname": "",
  "phone": "",
  "bio": "",
  "current_level": "beginner",
  "total_questions": 0,
  "accuracy": 0.0,
  "api_quota": 100,
  "api_used": 0,
  "streak": 0,
  "created_at": "2026-04-25TXX:XX:XX"
}
```

---

### 步骤 4：进行翻译练习

**操作步骤：**
1. 点击导航栏「翻译练习」
2. 在练习设置页面选择：
   - 翻译方向：`中译英`
   - 主题：`日常对话`
   - 难度：`初级`
   - 题目数量：`5题`
3. 点击「开始练习」

**预期结果：**
- 生成 5 道翻译题目
- 每道题显示中文原文和输入框
- 显示题目进度（如 1/5）

**API 调用验证：**

```bash
curl -X GET "http://localhost:8000/api/questions/generate?direction=zh_to_en&topic=daily&difficulty=beginner&quantity=5" ^
  -H "Authorization: Bearer %TOKEN%"
```

预期响应：
```json
{
  "questions": [
    {
      "id": 1,
      "source": "今天天气真好，我们去散步吧。",
      "target": "The weather is great today. Let's go for a walk.",
      "direction": "zh_to_en",
      "difficulty": "beginner",
      "topic": "daily",
      "is_level_test": false
    },
    ... 其他 4 道题目
  ]
}
```

---

### 步骤 5：答题并提交

**操作步骤：**
1. 在第 1 题输入：`The weather is good today. Let's go for a walk.`
2. 点击「下一题」
3. 在第 2 题输入：`I drink a cup of coffee every morning.`
4. 继续完成剩余 3 题
5. 最后一题点击「提交答案」

**预期结果：**
- 显示评测结果页面
- 每道题显示：
  - 原文
  - 你的答案
  - 参考答案
  - 得分（如 85 分）
  - 详细点评
- 显示总得分统计

**API 调用验证：**

```bash
curl -X POST "http://localhost:8000/api/evaluation/batch" ^
  -H "Content-Type: application/json" ^
  -H "Authorization: Bearer %TOKEN%" ^
  -d "{\"type\":\"practice\",\"direction\":\"zh_to_en\",\"submissions\":[{\"question_id\":1,\"user_answer\":\"The weather is good today. Let's go for a walk.\"},{\"question_id\":2,\"user_answer\":\"I drink a cup of coffee every morning.\"}]}"
```

预期响应：
```json
{
  "total": 2,
  "correct": 2,
  "average_score": 82.5,
  "items": [
    {
      "question_id": 1,
      "order": 1,
      "source": "今天天气真好，我们去散步吧。",
      "user_answer": "The weather is good today. Let's go for a walk.",
      "reference": "The weather is great today. Let's go for a walk.",
      "score": 85,
      "breakdown": {
        "accuracy": 34,
        "fluency": 26,
        "grammar": 17,
        "vocabulary": 8
      },
      "feedback": "<p>您的翻译整体表达清晰，<strong>得分为 85 分</strong>。</p><p>建议：\"good\" 可以用 \"great\" 更符合原文语气。</p>"
    },
    {
      "question_id": 2,
      "order": 2,
      "source": "我每天早上喝一杯咖啡。",
      "user_answer": "I drink a cup of coffee every morning.",
      "reference": "I drink a cup of coffee every morning.",
      "score": 100,
      "breakdown": {
        "accuracy": 40,
        "fluency": 30,
        "grammar": 20,
        "vocabulary": 10
      },
      "feedback": "<p>完美！您的翻译完全正确。</p>"
    }
  ]
}
```

---

### 步骤 6：查看学习统计

**操作步骤：**
1. 点击右上角用户头像
2. 选择「学习统计」

**预期结果：**
- 显示更新后的统计数据：
  - 总做题数：`5`
  - 正确率：根据答题情况显示（如 `80%`）
  - 当前等级：可能根据表现有所提升
- 显示能力成长图表
- 显示各主题正确率分布

**API 调用验证：**

```bash
curl -X GET "http://localhost:8000/api/stats/summary" ^
  -H "Authorization: Bearer %TOKEN%"
```

预期响应：
```json
{
  "total_questions": 5,
  "total_sessions": 1,
  "accuracy": 80.0,
  "avg_score": 75,
  "current_level": "beginner",
  "streak": 1,
  "elo": 1250
}
```

---

### 步骤 7：查看历史记录

**操作步骤：**
1. 点击导航栏「我的记录」
2. 查看刚才的练习记录

**预期结果：**
- 显示练习列表
- 每条记录显示：日期、主题、题目数量、正确率、平均得分
- 可点击查看详细答题情况

---

### 步骤 8：用户登出

**操作步骤：**
1. 点击右上角用户头像
2. 选择「退出登录」

**预期结果：**
- 清除登录状态
- 跳转到登录页面
- 导航栏恢复为未登录状态

---

## 🔌 API 接口详细说明

### 认证模块

| 方法 | 路径 | 说明 | 认证 |
|------|------|------|------|
| POST | /api/auth/register | 用户注册 | 否 |
| POST | /api/auth/login | 用户登录 | 否 |
| POST | /api/auth/refresh | 刷新令牌 | 否 |
| POST | /api/auth/logout | 退出登录 | 是 |
| GET | /api/auth/profile | 获取用户信息 | 是 |
| PUT | /api/auth/profile | 更新用户信息 | 是 |
| POST | /api/auth/change-password | 修改密码 | 是 |

### 题目模块

| 方法 | 路径 | 说明 | 认证 |
|------|------|------|------|
| GET | /api/questions/topics | 获取主题列表 | 否 |
| GET | /api/questions/generate | 生成练习题目 | 是 |
| GET | /api/questions/level-test | 获取定级测试题目 | 是 |
| POST | /api/questions/submit | 提交答题结果 | 是 |

### 评测模块

| 方法 | 路径 | 说明 | 认证 |
|------|------|------|------|
| POST | /api/evaluation/batch | 批量评测翻译 | 是 |
| GET | /api/evaluation/{id} | 获取单次评测结果 | 是 |
| GET | /api/evaluation/history | 获取评测历史 | 是 |

### 统计模块

| 方法 | 路径 | 说明 | 认证 |
|------|------|------|------|
| GET | /api/stats/summary | 统计概览 | 是 |
| GET | /api/stats/history | 学习历史 | 是 |
| GET | /api/stats/progress | 进度数据 | 是 |
| GET | /api/stats/weaknesses | 薄弱点分析 | 是 |
| GET | /api/stats/accuracy-by-topic | 各主题正确率 | 是 |

---

## ⚙️ 环境变量配置

### 后端环境变量

| 变量名 | 必填 | 默认值 | 说明 |
|--------|------|--------|------|
| SECRET_KEY | 否 | your-secret-key... | JWT 签名密钥，生产环境必须修改 |
| ALGORITHM | 否 | HS256 | JWT 算法 |
| ACCESS_TOKEN_EXPIRE_MINUTES | 否 | 30 | 访问令牌有效期（分钟） |
| REFRESH_TOKEN_EXPIRE_DAYS | 否 | 7 | 刷新令牌有效期（天） |
| DATABASE_URL | 否 | sqlite+aiosqlite:///./english_learning.db | 数据库连接 URL |
| OPENAI_API_KEY | 否 | （空） | OpenAI API Key，不配置则使用模拟数据 |
| OPENAI_MODEL | 否 | gpt-3.5-turbo | 使用的 AI 模型 |
| OPENAI_TIMEOUT | 否 | 60 | API 超时时间（秒） |
| CORS_ORIGINS | 否 | http://localhost:3000,http://localhost:5173 | 允许的跨域域名，逗号分隔 |

### 前端环境变量

| 变量名 | 必填 | 默认值 | 说明 |
|--------|------|--------|------|
| VITE_API_BASE_URL | 否 | /api | 后端 API 地址 |

---

## ❓ 常见问题

### Q1: 没有 OpenAI API Key 可以使用吗？

**A: 可以！** 系统设计了完整的模拟数据模式：
- 题目生成：使用预设的高质量题库
- AI 评测：使用模拟的评分和点评
- 所有功能均可正常使用

只需不配置 `OPENAI_API_KEY` 环境变量即可。

### Q2: 支持哪些数据库？

**A:**
- 开发环境：SQLite（默认，零配置）
- 生产环境：PostgreSQL（修改 `DATABASE_URL` 即可）

### Q3: 如何修改用户初始 API 配额？

**A:** 用户模型默认配额为 100 次/用户。如需修改，可以：
1. 注册后在数据库中直接修改 `users.api_quota` 字段
2. 或修改 `app/models/user.py` 中的默认值

### Q4: 如何重置数据库？

**A:** 删除数据库文件即可：
- Windows: 删除 `backend/english_learning.db`
- 重新启动服务会自动创建新数据库

### Q5: 前端构建后如何部署？

**A:** 执行 `npm run build` 后，将 `frontend/dist` 目录部署到任何静态文件服务器即可。

### Q6: API 返回的错误格式是怎样的？

**A:** 所有错误都返回统一的 JSON 格式：
```json
{
  "error": {
    "code": "AUTHENTICATION_ERROR",
    "message": "邮箱或密码错误",
    "details": {
      "email": "test@example.com"
    }
  }
}
```

---

## 📈 性能优化建议

### 开发环境
- 使用默认配置即可
- SQLite 足够支持开发测试

### 生产环境
1. **数据库**：使用 PostgreSQL 替代 SQLite
2. **缓存**：添加 Redis 缓存热点数据和 API 响应
3. **异步任务**：使用 Celery 处理耗时的 AI 调用
4. **负载均衡**：使用 Nginx 或云服务商的负载均衡
5. **监控**：添加 Prometheus + Grafana 监控

---

## 🤝 开发指南

### 代码规范

#### Python 后端
- 遵循 PEP 8 规范
- 使用类型注释
- 函数和类添加文档字符串
- 使用自定义异常类进行错误处理

#### JavaScript 前端
- 使用 ES6+ 语法
- 添加 JSDoc 类型注释
- 使用 Pinia 进行状态管理
- 组件使用 Composition API

### 添加新主题

在 `backend/app/api/questions.py` 中的 `TOPICS` 列表添加新主题：
```python
TOPICS = [
    {"value": "daily", "label": "日常对话"},
    {"value": "business", "label": "商务沟通"},
    # 添加新主题
    {"value": "sports", "label": "体育"},
]
```

同时在 `backend/app/services/ai_service.py` 的 `_get_mock_questions` 方法中添加对应模拟数据。

---

## 📄 许可证

MIT License

---

## 📞 技术支持

如遇到问题，请：
1. 检查控制台错误信息
2. 查看后端日志
3. 确认环境变量配置正确
4. 检查端口是否被占用

---

## ✅ 快速检查清单

启动项目前确认：

- [ ] Python 3.11+ 已安装
- [ ] Node.js 18+ 已安装
- [ ] 后端依赖已安装 (`pip install -r requirements.txt`)
- [ ] 前端依赖已安装 (`npm install`)
- [ ] 后端服务运行在 8000 端口
- [ ] 前端服务运行在 3000 端口
- [ ] 可访问 http://localhost:3000
- [ ] 可访问 http://localhost:8000/docs

---

祝你学习愉快！📚✨
