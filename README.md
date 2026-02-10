# 🚀 复盘助手 (Review Assistant) - 快速开始文档

本文档将帮助你快速搭建开发环境，启动前端和后端服务，并开始调试。

## 1. 环境准备

在开始之前，请确保你的系统已安装：

- **Node.js**: 建议版本 v18.17.0 或更高（用于前端 Next.js）。
- **Python**: 建议版本 3.8 或更高（用于后端 FastAPI）。
- **Git**: 用于代码版本控制。

---

## 2. 后端启动 (Backend)

后端服务负责处理数据存储、RAG 检索和与 DeepSeek 大模型的交互。

### 步骤 2.1: 进入后端目录

```bash
cd e:\Oliver\博二\review-app\review_assistant
```

### 步骤 2.2a: 检查与安装 Python 环境 (Miniconda)

如果你尚未安装 Python，或者希望使用隔离的环境管理，强烈推荐安装 **Miniconda**。

1. **下载 Miniconda**:
   访问 [Miniconda 官网](https://docs.conda.io/en/latest/miniconda.html)，根据你的操作系统（Windows/Mac/Linux）下载对应的安装包。

2. **安装**:
   运行下载的安装程序，按照提示完成安装。建议勾选 "Add Miniconda3 to my PATH environment variable"（Windows 用户）以便在终端直接使用。

3. **验证**:
   打开新的终端窗口，输入以下命令检查是否安装成功：
   ```bash
   conda --version
   ```

4. **创建环境** (可选但推荐):
   ```bash
   conda create -n review-assistant python=3.10
   conda activate review-assistant
   ```

### 步骤 2.2b: 安装项目依赖

建议使用虚拟环境（上一步已创建）：

```bash
# 激活 Conda 环境
conda activate review-assistant
```

安装所需 Python 包：

```bash
pip install -r requirements.txt
```

### 步骤 2.3: 配置环境变量

在后端根目录下创建一个名为 `.env` 的文件，并添加你的 DeepSeek API Key：

```env
# .env 文件内容
DEEPSEEK_API_KEY=sk-your-api-key-here
```
> **注意**: 请将 `sk-your-api-key-here` 替换为你真实的 DeepSeek API Key。后端服务强依赖此 Key 进行总结和对话。

### 步骤 2.4: 启动服务

使用 `uvicorn` 启动 FastAPI 服务：

```bash
uvicorn main:app --reload
```

- **服务地址**: `http://127.0.0.1:8000`
- **API 文档 (Swagger UI)**: `http://127.0.0.1:8000/docs` (用于调试后端接口)

---

---

> **前端技术栈说明**: 
> 本项目前端基于 **Next.js 15** (App Router) + **TypeScript** + **Tailwind CSS** 构建。使用了以下核心库：
> - **React 19**: UI 框架
> - **Lucide React**: 图标库 (用于 UI 图标)
> - **Framer Motion**: 动画库 (用于页面过渡和交互动画)
> - **shadcn/ui 相关**: UI 组件工具库
> 
> 这些依赖已在 `package.json` 中配置完成。执行 `npm install` 即可一键安装全部依赖。

---

## 3. 前端启动 (Frontend)

前端应用是基于 Next.js 构建的用户界面，负责与用户交互并调用后端 API。

### 步骤 3.1: 进入前端目录

新建一个终端窗口，进入前端项目目录：

```bash
cd e:\Oliver\博二\review-app\review_assistant\my-vibe-app
```

### 步骤 3.2: 安装依赖

项目的所有前端依赖（包括 React、Next.js、Lucide、Framer Motion 等）已在 `package.json` 中配置好。使用 `npm` (或 `yarn`/`pnpm`) 一键安装：

```bash
npm install
# 或者
yarn install
```

> **注意**: 首次安装可能需要几分钟，请耐心等待。

### 步骤 3.3: 启动开发服务器

```bash
npm run dev
# 或者
yarn dev
```

- **应用地址**: `http://localhost:3000`

---

## 4. 开始调试与使用

### 4.1 访问应用

打开浏览器，访问 **[http://localhost:3000](http://localhost:3000)**。
你将看到复盘助手的首页，包含“History”列表和“Hold to chat”按钮。

### 4.2 核心功能测试

1.  **快速复盘 (Quick Summary)**:
    - 点击底部的麦克风图标或输入文字。
    - 服务端会识别意图并生成结构化的复盘总结。
2.  **深度复盘 (Deep Review)**:
    - 输入“我想复盘一下...”触发深度模式。
    - 系统会根据你的历史记录（RAG）和当前输入进行多轮追问。
3.  **查看历史**:
    - 在首页查看已生成的复盘卡片，点击可进入详情页查看或编辑。

### 4.3 常见问题排查

- **后端报错 `DEEPSEEK_API_KEY not found`**:
    - 检查后端目录下是否存在 `.env` 文件，且内容格式正确。
- **前端无法连接后端**:
    - 确保后端服务已在 `http://127.0.0.1:8000` 正常运行。
    - 检查前端 `next.config.js` 或 API 调用逻辑是否正确指向了后端地址（通常通过 Next.js Rewrite 或直接 CORS 调用）。
- **语音录制失败**:
    - 检查浏览器是否授予了麦克风权限。
    - 确保后端 `pyaudio` 相关依赖已正确安装（Windows 下可能需要 `pip install pipwin` 然后 `pipwin install pyaudio`，或者直接下载对应 whl 文件安装）。

---

祝开发愉快！🚀
