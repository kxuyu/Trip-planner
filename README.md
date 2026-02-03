# 智能旅行助手 🌍✈️
# conda activate llm-universe
# 后端运行方式 cd backend ; python run.py ;   http://localhost:8000/docs  查看API文档
# 前端运行方式 cd fronted ; npm run dev ; http://localhost:5173  使用应用
# ###################################
![Python](https://img.shields.io/badge/Python-3.10+-blue.svg)
![FastAPI](https://img.shields.io/badge/FastAPI-0.109+-green.svg)
![LangGraph](https://img.shields.io/badge/LangGraph-0.1+-orange.svg)
![MCP](https://img.shields.io/badge/Protocol-MCP-purple.svg)
![Vue3](https://img.shields.io/badge/Frontend-Vue3-brightgreen.svg)

**Agentic Travel** 是一个全栈 AI 旅行助手应用。它利用 **LangGraph** 构建多智能体协作流，结合 **MCP (Model Context Protocol)** 协议连接高德地图实时数据，为用户生成包含景点、餐饮、酒店、交通及预算的结构化旅行方案。

本项目旨在解决传统 RAG 系统的幻觉问题和数据滞后问题，通过**确定性代码逻辑与生成式 AI 的深度融合**，实现真实可落地的智能规划。

## ✨ 核心特性 (Key Features)

- **🧠 多智能体状态机 (LangGraph)**: 采用 `Plan-Execute-Reflect` 架构，并行执行景点、天气、酒店搜索任务，端到端响应速度提升 300%。
- **🔌 MCP 协议集成**: 使用官方 `mcp` Python SDK 实现 Client 端，通过 `stdio` 协议与高德地图子进程通信，实现业务逻辑与工具层的彻底解耦。
- **⚡ 全链路异步 (Async/Await)**: 基于 FastAPI + Uvicorn 实现高并发架构，引入 `asyncio.Lock` 解决多 Agent 并发调用 MCP 时的进程竞争问题。
- **🛡️ 结构化输出治理**: 结合 Pydantic Schema 与 Prompt Engineering，配合后端逻辑后处理 (Post-processing)，解决大模型输出 JSON 格式漂移与字段缺失问题。
- **🗺️ 交互式地图**: 前端集成高德地图 JS API 2.0，支持动态路线绘制与 POI 打点。

## 🏗️ 技术栈

### 后端
- **框架**: HelloAgents (基于SimpleAgent)
- **API**: FastAPI
- **MCP工具**: amap-mcp-server (高德地图)
- **LLM**: 支持多种LLM提供商(OpenAI, DeepSeek等)

### 前端
- **框架**: Vue 3 + TypeScript
- **构建工具**: Vite
- **UI组件库**: Ant Design Vue
- **地图服务**: 高德地图 JavaScript API
- **HTTP客户端**: Axios


## 🏗️ 技术架构

```mermaid
graph TD
    User[用户前端 Vue3] -->|HTTP/REST| API[FastAPI 后端]
    API -->|Async| Agent[LangGraph 编排层]
    
    subgraph "智能体工作流"
        Agent -->|并行| SearchA[景点搜索节点]
        Agent -->|并行| SearchB[天气查询节点]
        Agent -->|并行| SearchC[酒店推荐节点]
        SearchA & SearchB & SearchC --> Planner[规划决策节点]
    end
    
    subgraph "工具与协议层"
        SearchA & SearchB & SearchC -->|JSON-RPC| MCP[MCP Client]
        MCP -->|Stdio| Amap[高德地图 MCP Server]
    end
    
    Planner -->|结构化 JSON| API

## 📁 项目结构

```
Trip_plannr/
├── backend/
│   ├── app/
│   │   ├── agents/       # LangGraph 智能体编排
│   │   ├── services/     # 业务服务层 (MCP Client 实现)
│   │   ├── api/          # FastAPI 路由与生命周期管理
│   │   └── models/       # Pydantic 数据模型
│   ├── run.py            # 启动脚本
│   └── config.py         # 配置管理
└── frontend/             # Vue3 前端项目
```

## 🚀 快速开始

### 前提条件

- Python 3.10+
- Node.js 16+
- 高德地图API密钥 (Web服务API和Web端(JS API))
- LLM 智谱 AI / OpenAI API Key

### 后端安装

1. 进入后端目录
```bash
cd backend
```

2. 创建虚拟环境
```bash
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
```

3. 安装依赖
```bash
pip install -r requirements.txt
```

4. 配置环境变量
```bash
cp .env.example .env
# 编辑.env文件,填入你的API密钥
```

5. 启动后端服务
```bash
uvicorn app.api.main:app --reload --host 0.0.0.0 --port 8000
```

### 前端安装

1. 进入前端目录
```bash
cd frontend
```

2. 安装依赖
```bash
npm install
```

3. 配置环境变量
```bash
# 创建.env文件, 填入高德地图Web API Key 和 Web端JS API Key
cp .env.example .env
```

4. 启动开发服务器
```bash
npm run dev
```

5. 打开浏览器访问 `http://localhost:5173`

## 📝 使用指南

1. 在首页填写旅行信息:
   - 目的地城市
   - 旅行日期和天数
   - 交通方式偏好
   - 住宿偏好
   - 旅行风格标签

2. 点击"生成旅行计划"按钮

3. 系统将:
   - 生成初步计划
   - Agent自动调用高德地图MCP工具搜索景点
   - Agent获取天气信息和路线规划
   - 整合所有信息生成完整行程

4. 查看结果:
   - 每日详细行程
   - 景点信息与地图标记
   - 交通路线规划
   - 天气预报
   - 餐饮推荐


## 📄 API文档

启动后端服务后,访问 `http://localhost:8000/docs` 查看完整的API文档。

主要端点:
- `POST /api/trip/plan` - 生成旅行计划
- `GET /api/map/poi` - 搜索POI
- `GET /api/map/weather` - 查询天气
- `POST /api/map/route` - 规划路线



