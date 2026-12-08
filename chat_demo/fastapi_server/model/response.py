"""
统一的接口返回封装（model 包内）

约定：所有非流式接口统一返回下面两种 JSON 结构

成功（HTTP 200）：
    {
        "code": 0,          # 业务状态码，0 = 成功
        "message": "success",
        "data": { ... }     # 真正的业务数据
    }

失败（HTTP 4xx / 5xx）：
    {
        "code": 400,        # 业务状态码，非 0 = 失败
        "message": "参数错误：xxx",
        "data": null
    }

说明：
    - 流式接口（/chat）走 SSE 协议，逐块返回 {"type": ..., "delta": ...}，
      不受本模块 JSON 结构约束。
    - 接口里只需要 return ok(...) / return fail(...)，前端统一按
      data.code 判断成功与否。
"""
from typing import Any

from fastapi.responses import JSONResponse


# ============================================================
# 统一的正确返回函数
# ============================================================
def ok(data: Any = None, message: str = "success", code: int = 0) -> JSONResponse:
    """统一的正确返回函数。

    参数：
        data    : 真正的业务数据，没有则默认 None
        message : 给前端的提示信息，默认 "success"
        code    : 业务状态码，0 表示成功
    返回：
        {"code": 0, "message": "success", "data": ...}，HTTP 200
    """
    return JSONResponse(content={
        "code": code,
        "message": message,
        "data": data,
    })


# ============================================================
# 统一的错误返回函数
# ============================================================
def fail(
    message: str = "请求失败",
    code: int | None = None,
    data: Any = None,
    http_status: int = 400,
) -> JSONResponse:
    """统一的错误返回函数。

    参数：
        message     : 错误描述，会原样透传给前端展示
        code        : 业务状态码，默认跟随 http_status（保证 HTTP 状态码与业务码一致）
        data        : 出错时携带的附加数据，默认 None
        http_status : HTTP 状态码，默认 400（参数类错误）
    返回：
        {"code": 非0, "message": "...", "data": null}，HTTP 4xx / 5xx
    """
    if code is None:
        code = http_status
    return JSONResponse(
        content={
            "code": code,
            "message": message,
            "data": data,
        },
        status_code=http_status,
    )
