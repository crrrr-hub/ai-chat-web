"""
DeepSeek 网页版后端（教学版：只写三个接口）

接口：
    GET  /deepseek     自检：服务是否启动、API Key 是否配置
    POST /chat         普通对话（SSE 流式）
    POST /chat_upload  上传图片并提问（返回完整回答）

说明：
    - 不需要工具调用，就是最简单的一问一答
    - 服务端不保存对话记录，前端把整段 messages 历史原样传回即可
    - 启动：在 fastapi_server 目录下执行  uv run python main.py
"""
import base64
import json
import os
from typing import Any

from pydantic import BaseModel
import uvicorn
from dotenv import load_dotenv
from fastapi import Body, FastAPI, File, Form, HTTPException, Request, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, StreamingResponse
from openai import OpenAI

# 说明：main.py 以脚本方式直接运行（python main.py），model 会作为顶层包被导入，
#       因此这里用绝对导入而非 .model，pyright 的隐式相对导入提示可忽略。
from model import fail, ok  # pyright: ignore[reportImplicitRelativeImport]

# ============================================================
# 1. 读取配置


DEEPSEEK_API_KEY = os.getenv("DEEPSEEK_API_KEY", "")
CHAT_MODEL = os.getenv("DEEPSEEK_CHAT_MODEL",
                       "deepseek-v4-flash")                       # 文字对话
VISION_MODEL = os.getenv("DEEPSEEK_VISION_MODEL",
                         "deepseek-v4-flash-vision-exp")        # 图像理解

client = OpenAI(api_key=DEEPSEEK_API_KEY or "empty",
                base_url=os.getenv("DEEPSEEK_BASE_URL", "https://api.deepseek.com"))

# 允许 Vue 前端跨域访问
app = FastAPI(title="DeepSeek 后端", description="三个接口版", version="1.0.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"]
)


@app.exception_handler(HTTPException)
async def http_exception_handler(_request: Request, exc: HTTPException) -> JSONResponse:
    """把代码里 raise 的 HTTPException 统一转成 {"code","message","data"} 结构"""
    return fail(message=str(exc.detail), http_status=exc.status_code)


def check_key():
    """请求前先确认 API Key 已配置"""
    if not DEEPSEEK_API_KEY:
        raise HTTPException(
            status_code=400, detail="未配置 DEEPSEEK_API_KEY，请先创建 .env 文件（参考 .env.example）")


# ============================================================
# 2. 接口一：自检
# ============================================================
@app.get("/deepseek")
def deepseek():
    """前端启动时调用，确认后端正常、顺便拿到默认模型名"""
    return ok(
        data={
            "api_key_configured": bool(DEEPSEEK_API_KEY),
            "default_models": {"chat": CHAT_MODEL, "vision": VISION_MODEL},
        },
        message="DeepSeek 后端已启动",
    )


# ============================================================
# 3. 接口二：普通对话（SSE 流式，打字机效果）
#    和 base_demo 的流式代码一样，只是把 print 换成 yield 发往前端


# 前端请求示例
"""
const response = await fetch('http://127.0.0.1:8000/chat', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({
    messages: [
      { role: 'user', content: '你好' },
      { role: 'assistant', content: '你好！有什么可以帮你的？' },
      { role: 'user', content: '今天天气怎么样？' }
    ],
    model: 'deepseek-v4-flash'  // 可选
  })
})
"""
# ============================================================


@app.post("/chat")
def chat(
    payload=Body(...)
):
    """请求体：{"messages": [...], "model": "可选"}"""
    check_key()

    messages: list[dict[str, Any]] = payload.get("messages") or []
    if not messages:
        raise HTTPException(status_code=422, detail="messages 不能为空")
    model: str = payload.get("model") or CHAT_MODEL

    return StreamingResponse(
        chat_stream(messages, model),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache"},
    )


# return一次性返回    yield逐块返回
def chat_stream(messages: list[Any], model: str):
    """真正和 DeepSeek 对话的地方（照抄 base_demo 的 03 号脚本写法）"""
    try:
        # 和 base_demo/03流式输出 推理和回答分开.py 里的参数一模一样
        response = client.chat.completions.create(
            model=model,                                # 模型名
            messages=messages,                          # 对话历史
            stream=True,                                # 流式返回
            reasoning_effort="medium",                  # 推理强度：low / medium / high
            extra_body={"thinking": {"type": "enabled"}},  # 开启深度思考
        )
    except Exception as e:
        # 还没开始发数据，出错时以 error 事件通知前端
        yield f"data: {json.dumps({'type': 'error', 'message': str(e)}, ensure_ascii=False)}\n\n"
        return

    # 逐块接收，和 base_demo 里的 for chunk in response 写法一致
    for chunk in response:
        delta = chunk.choices[0].delta

        # 推理过程（深度思考返回的内容）
        reasoning = getattr(delta, "reasoning_content", None)
        if reasoning:
            yield f"data: {json.dumps({'type': 'reasoning', 'delta': reasoning}, ensure_ascii=False)}\n\n"

        # 正式回答
        if delta.content:
            yield f"data: {json.dumps({'type': 'content', 'delta': delta.content}, ensure_ascii=False)}\n\n"

    # 回答结束
    yield 'data: {"type": "done"}\n\n'


# ============================================================
# 4. 接口三：上传图片提问（和 base_demo 的图像理解代码一样，非流式）
# ============================================================
@app.post("/chat_upload")
def chat_upload(
    file: UploadFile = File(..., description="图片文件"),
    question: str = Form("这张图片里有什么？", description="对图片提的问题"),
):
    check_key()

    content = file.file.read()
    if not content:
        raise HTTPException(status_code=422, detail="图片文件为空")

    # 图片转成 base64（参考 base_demo 的 11 图像理解.py）
    b64 = base64.b64encode(content).decode("utf-8")
    mime = file.content_type or "image/jpeg"
    # 确保 mime 是 DeepSeek 支持的图片类型（webp/png/jpeg/gif）
    if not mime.startswith("image/"):
        mime = "image/jpeg"
    image_url = f"data:{mime};base64,{b64}"

    try:
        response = client.chat.completions.create(
            model=VISION_MODEL,
            messages=[{
                "role": "user",
                "content": [
                    {"type": "text", "text": question},
                    {"type": "image_url", "image_url": {"url": image_url}},
                ],
            }],
        )
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"图片理解失败：{e}")
    return ok({"reply": response.choices[0].message.content})
