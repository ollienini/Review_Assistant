# 复盘助手 (Review Assistant) - 后端工程文档

这是一个基于 Python FastAPI、SQLite 和 ChromaDB 构建的复盘助手后端服务。核心功能是将用户的碎片化经历转化为结构化的 SOP (标准作业程序)，并支持基于 DeepSeek API 的多轮深度复盘对话。

## 🛠️ 技术栈
- **Web 框架**: FastAPI
- **数据库**: SQLite (存储结构化数据), ChromaDB (存储向量数据用于 RAG)
- **AI 模型**: DeepSeek-V3 (用于对话和总结)
- **ORM**: SQLAlchemy

## 🚀 快速开始

### 1. 环境准备

确保已安装 Python 3.8+。

```bash
# 安装依赖
pip install -r requirements.txt
```

### 2. 配置 API Key (仅 .env)

**必须**在项目根目录下创建一个 `.env` 文件，并填入你的 DeepSeek API Key。程序将**仅**从该文件中读取配置，不接受终端环境变量。

**文件: `.env`**
```env
DEEPSEEK_API_KEY=sk-your-real-key-here
```

### 3. 启动服务

```bash
uvicorn main:app --reload
```
服务默认运行在 `http://127.0.0.1:8000`。

---

## 📖 API 使用说明

### 1. 快速模式 (Quick Mode)
适用于快速记录碎碎念，系统会自动总结并存储。

- **Endpoint**: `POST /api/process`
- **Payload**:
```json
{
  "text": "今天学习了 FastAPI 的依赖注入，感觉比 Flask 更灵活。",
  "mode": "quick"
}
```
- **Response**: 返回总结后的内容和项目 ID。

### 2. 深度复盘模式 (Deep Mode)
适用于系统性复盘。包含意图识别、RAG (历史检索) 和多轮对话。

#### 第一步：启动对话
- **Endpoint**: `POST /api/process`
- **Payload**:
```json
{
  "text": "我想复盘一下上周的项目进度。",
  "mode": "deep"
}
```
- **Response**:
```json
{
  "status": "continue",
  "mode": "deep",
  "message": "好的，你需要复盘的具体是哪个项目？主要遇到了什么问题？",
  "session_id": "550e8400-e29b-41d4-a716-446655440000",
  "system_message": "You are a helpful review assistant... Relevant Past Experience: ..."
}
```
> **核心机制说明**: 
> 1. **全剧会话**: 调用 Deep Mode 会重置服务器的当前会话。
> 2. **RAG 检索**: 系统根据你的输入，在 ChromaDB 中查找最相关的历史项目总结，并已存入服务端会话。

#### 第二步：多轮对话 (Multi-turn Context)
后端现在维护一个**全局会话 (Global Session)**。调用 `/api/process (deep)` 会自动重置该会话。后续对话无需传递 ID。

- **Endpoint**: `POST /api/chat`
- **Payload**: 
```json
{
  "content": "是 Review Assistant 的后端开发，主要问题是环境配置。"
}
```

#### 第三步：一键总结 (One-Click Summary)
当用户点击“结束复盘”或“生成总结”时，调用此接口。后端将根据当前全局会话生成结构化 SOP，并自动清除会话。

- **Endpoint**: `POST /api/summary`
- **Payload**: `{}` (空 JSON)
- **Response**: 返回生成的 SOP 数据和项目 ID。

---

## 🐞 可视化调试 (Visual Debugging)

由于本项目基于 FastAPI 开发，服务启动后自带交互式文档，这是最直观的调试方式。

1. **启动服务**:
   ```bash
   uvicorn main:app --reload
   ```
2. **访问 Swagger UI**:
   - 打开浏览器访问: [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)
   - 你可以在页面上直接看到所有 API 接口（`/api/process`, `/api/chat` 等）。
   - 点击 **"Try it out"** 按钮，填写请求 JSON，点击 **"Execute"** 即可发送请求并查看完整的响应数据。

3. **访问 ReDoc** (另一种文档风格):
   - 打开浏览器访问: [http://127.0.0.1:8000/redoc](http://127.0.0.1:8000/redoc)

---

## 📂 项目结构
