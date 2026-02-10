# 可视化调试界面 (Swagger UI) 使用详解

本工程使用 RESTful API 风格，FastAPI 自动生成的 Swagger UI 提供了非常直观的交互式文档。

## 1. 界面概览

启动服务后访问 [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)，你会看到如下结构：

- **Header**: 标题 "Review Assistant API"，显示版本和描述。
- **Schemes**: 协议 (HTTP/HTTPS)。
- **Endpoint List**: API 接口列表，按颜色区分请求方法 (GET 蓝色, POST 绿色 等)。

### 常用接口说明
- **`POST /api/process`**: **核心接口**。用于处理用户的初始输入（文本），并根据 `mode` (quick/deep) 进行路由处理。
- **`POST /api/chat`**: **多轮对话接口**。用于 Deep Mode (深度复盘) 模式下的后续对话交互。
- **`GET /api/debug/history`**: **调试接口**。查看当前全局会话的完整历史记录 (JSON 格式)。
### 核心机制：全局会话 (Global Session)
Deep Mode 现在采用**单用户全局会话**机制。

1.  **Start**: 调用 `/api/process (deep)` 会**重置**当前会话。
2.  **Chat**: 调用 `/api/chat` 会自动追加到当前会话。
3.  **Summary**: 调用 `/api/summary` 会总结当前会话并清空。

**请求示例 (第二轮对话)**：
只需发送内容，无需 ID。

```json
{
  "content": "是 Review Assistant 后端开发。"
}
```

---

## 2. 如何进行调试 (Try it out)

以 `POST /api/process` 为例：

1.  **点击接口栏**: 点击绿色条 `POST /api/process`，展开详情面板。
2.  **点击 "Try it out"**: 在面板右上角有一个 `Try it out` 按钮，点击后进入编辑模式。
3.  **填写 Request body**:
    - 你会看到一个 `Request body` 编辑框，里面有默认的 JSON 格式。
    - **text**: 输入你的测试内容，例如 "今天复盘一下工作"。
    - **mode**: 输入模式，"quick" (快速) 或 "deep" (深度)。
    - **voice_file**: (选填) 目前仅作为占位符，传 null 或删除该字段即可。
4.  **点击 "Execute"**: 蓝色大按钮。点击后浏览器会向后台发送真实的 HTTP 请求。

---

## 3. 结果解读 (Responses)

点击 Execute 后，下方会出现 **Server response** 区域：

- **Code**: HTTP 状态码。
    - `200`: **成功**。请求被成功处理。
    - `422`: **参数错误**。通常是你 JSON 格式写错了，或者缺了必填字段。
    - `500`: **服务器错误**。后端代码报错了 (看终端日志排查)。
- **Response body**: 服务端返回的数据 (JSON)。
    - 对于 Quick Mode，你会看到 `project_id` 和 `summary`。
    - 对于 Deep Mode，你会看到 `message` (机器人的回复) 和 `system_message` (上下文记忆)。

---

## 4. 常见名词解释

- **Schemas (最下方)**: 数据模型定义。
    - 展示了 `UserInput`, `ProjectResponse` 等数据结构包含哪些字段、类型是什么。
- **Curl**:
    - 界面上会显示生成的 `curl` 命令。你可以直接复制这个命令在终端运行，方便脚本测试。

---

## 5. 深度复盘完整流程 (Deep Mode Flow)

此模式为 **单用户全局会话 (Single-Session)**。

1.  **启动 (Start)**:
    - 接口: `POST /api/process`
    - Payload: `{"text": "...", "mode": "deep"}`
    - 效果: **重置** 全局会话，开启新一轮复盘。

2.  **对话 (Chat)**:
    - 接口: `POST /api/chat`
    - Payload: `{"content": "..."}`  (无需 session_id)
    - 效果: 追加内容到当前会话。

3.  **总结 (Summary)**:
    - 接口: `POST /api/summary`
    - Payload: `{}` (空 JSON)
    - 效果: 总结当前会话，存档，并 **清空** 会话。
