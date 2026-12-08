"""
model 包：统一接口返回结构

用法：
    from model import ok, fail

    @app.get("/ping")
    def ping():
        return ok({"hello": "world"})     # 成功

    @app.get("/boom")
    def boom():
        return fail(message="出错了")       # 失败
"""
from model.response import fail, ok

__all__ = ["ok", "fail"]
