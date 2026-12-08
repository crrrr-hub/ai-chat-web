# 鸿芯 AI 助手（Web 端）

对标 DeepSeek 网页版的轻量 AI 对话应用：FastAPI 提供 SSE 流式接口，Vue 3 + Vite 实现打字机式输出，支持多轮对话、图片上传提问和 Markdown 渲染。

## 目录结构

```
deepseek_chat_demo/
├── base_demo/                 # DeepSeek API 基础练习
│   ├── 01首次调用api.py
│   ├── 02流式输出.py
│   ├── 03流式输出 推理和回答分开.py
│   ├── 04多轮对话.py
│   ├── 05JSON Output.py
│   └── 06Tool_Calls_*.py      # Function Calling 标准流程
└── chat_demo/                 # 完整 Web 应用
    ├── fastapi_server/        # 后端（SSE 流式对话）
    │   ├── main.py
    │   └── .env.example
    └── vue_demo/              # 前端（Vue 3 + Vite + marked）
```

## 后端接口

| 方法 | 路径 | 说明 |
| --- | --- | --- |
| GET | `/deepseek` | 自检：服务是否启动、API Key 是否配置 |
| POST | `/chat` | 普通对话，SSE 流式返回 |
| POST | `/chat_upload` | 上传图片并提问，返回完整回答 |

服务端无状态，不保存对话记录，前端每次把完整 `messages` 历史传回。

## 快速开始

1. 配置密钥：

```bash
cd chat_demo/fastapi_server
cp .env.example .env      # 填入 DEEPSEEK_API_KEY
```

2. 启动后端：

```bash
uv sync
uv run python main.py     # 默认 8000 端口
```

3. 启动前端：

```bash
cd chat_demo/vue_demo
npm install
npm run dev
```

浏览器打开 Vite 提示的地址即可对话。

## 说明

`.env` 含真实 API Key，不纳入版本库；如需运行请自行申请 DeepSeek API Key。
