# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## 项目概述

英语翻译学习平台 (English Learning Platform) - AI 驱动的智能翻译学习网站，支持中译英/英译中测试，AI 生成题目和点评，难度自适应。

## 常用命令

### 后端 (Python/FastAPI)

```bash
cd english-learning/backend

# 启动开发服务器
uvicorn app.main:app --reload

# 安装依赖
pip install -r requirements.txt
```

### 前端 (Vue 3/Vite)

```bash
cd english-learning/frontend

# 安装依赖
npm install

# 开发模式
npm run dev

# 构建生产版本
npm run build

# 代码检查
npm run lint
```

### Docker 部署

```bash
docker-compose up -d
```

## 项目架构

### 后端 (FastAPI)

```
backend/app/
├── main.py                 # FastAPI 应用入口，路由注册
├── core/config.py          # 配置管理 (pydantic-settings)
├── db/
│   └── database.py         # SQLAlchemy 异步引擎配置
├── auth/
│   └── auth.py             # JWT 认证、密码哈希、依赖注入
├── models/
│   ├── user.py             # User 模型 (ELO评分、学习统计)
│   └── question.py         # Question/Submission 模型
├── schemas/                # Pydantic 请求/响应模型
├── api/
│   ├── auth.py             # 认证路由 (注册/登录/刷新Token)
│   ├── questions.py        # 题目路由 (生成/定级测试/历史)
│   ├── evaluation.py       # 评测路由 (AI批量评测)
│   └── stats.py            # 统计路由
└── services/
    ├── ai_service.py       # OpenAI API 集成 (含mock数据)
    └── difficulty_service.py  # ELO难度自适应算法
```

### 前端 (Vue 3)

```
frontend/src/
├── main.js                 # Vue 应用入口，Pinia/Router 配置
├── App.vue                 # 根组件
├── router/index.js         # 路由守卫 (requiresAuth)
├── stores/
│   ├── user.js             # 用户状态管理 (JWT token)
│   └── practice.js         # 练习状态管理
├── api/                    # Axios 封装
│   ├── axios.js            # 请求/响应拦截器
│   ├── auth.js
│   ├── questions.js
│   ├── evaluation.js
│   └── stats.js
└── views/                  # 页面组件
    ├── HomeView.vue        # 首页
    ├── LoginView.vue       # 登录
    ├── RegisterView.vue    # 注册
    ├── PracticeView.vue    # 练习页
    ├── LevelTestView.vue   # 定级测试
    ├── HistoryView.vue     # 历史记录
    ├── StatsView.vue       # 统计页
    └── ProfileView.vue     # 个人信息
```

### 数据库模型

- **User**: id, email, hashed_password, nickname, api_quota, current_level, current_elo (ELO评分), total_questions, correct_count, streak
- **Question**: id, user_id, source, target, direction (zh_to_en/en_to_zh), difficulty (beginner/intermediate/advanced), topic, is_cached
- **Submission**: id, user_id, question_id, user_answer, accuracy_score, fluency_score, grammar_score, vocabulary_score, total_score, feedback

### API 端点

| 模块 | 端点 | 说明 |
|------|------|------|
| 认证 | POST /api/auth/register | 注册 |
| 认证 | POST /api/auth/login | 登录 |
| 认证 | POST /api/auth/refresh | 刷新Token |
| 认证 | GET /api/auth/profile | 获取用户信息 |
| 题目 | GET /api/questions/topics | 获取主题列表 |
| 题目 | GET /api/questions/generate | 生成练习题目 |
| 题目 | GET /api/questions/level-test | 定级测试 |
| 评测 | POST /api/evaluation/batch | 批量AI评测 |
| 统计 | GET /api/stats/summary | 统计概览 |

### 技术栈

- **后端**: FastAPI + SQLAlchemy async + Pydantic + JWT (python-jose) + OpenAI
- **前端**: Vue 3 + Vite + Pinia + Vue Router + Element Plus + Chart.js
- **数据库**: SQLite (开发) / PostgreSQL (生产)
- **部署**: Docker + Nginx

## 关键实现细节

### AI 服务
- `ai_service.py` 包含 `generate_questions()` 和 `evaluate_translation()` 方法
- 无 API key 时自动返回 mock 数据用于测试
- 评测维度: accuracy(40%), fluency(30%), grammar(20%), vocabulary(10%)

### 难度自适应 (ELO)
- `difficulty_service.py` 实现 ELO 评分系统
- 等级阈值: beginner(0-999), intermediate(1000-1599), advanced(1600+)
- `calculate_new_elo()` 根据题目难度和得分动态调整用户 ELO

### 认证流程
- Access Token: 30分钟过期
- Refresh Token: 7天过期
- Token 刷新机制在前端 `user.js` store 中实现
