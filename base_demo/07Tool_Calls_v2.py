import os
import json
from openai import OpenAI

client = OpenAI(
    api_key=os.environ.get('DEEPSEEK_API_KEY'),
    base_url="https://api.deepseek.com",
)


def send_messages(messages):
    response = client.chat.completions.create(
        model="deepseek-v4-flash",
        messages=messages,
        tools=tools,
        tool_choice="auto"  # auto表示让模型自动决定
    )
    return response.choices[0].message

# 自定义的方法，模拟获取天气


def get_weather(location):
    """模拟获取天气"""
    weather_data = {
        "杭州": "24℃ 晴",
        "北京": "18℃ 多云",
        "上海": "22℃ 小雨",
        "广州": "28℃ 晴",
        "深圳": "26℃ 多云"
    }
    # 第一个参数是key 第二个是默认值
    return weather_data.get(location, f"{location} 天气未知，默认温度20℃")


tools = [
    {
        # 工具类型：固定为 "function"，表示这是一个函数调用工具
        "type": "function",
        # function 对象：定义具体的函数信息
        "function": {
            # 函数名称：API 会根据这个名称来调用对应的函数
            "name": "get_weather",
            # 函数描述：告诉模型这个函数的作用，帮助模型判断何时调用
            "description": "获取某个地点的天气，用户应先提供地点信息。",
            # 参数定义：描述函数需要哪些参数
            "parameters": {
                # 参数类型：固定为 "object"，表示这是一个对象
                "type": "object",
                # 属性列表：定义每个参数的详细信息
                "properties": {
                    # location 参数
                    "location": {
                        # 参数类型：字符串类型
                        "type": "string",
                        # 参数描述：说明这个参数的含义和格式示例
                        "description": " 例如：杭州、北京、上海、广州、深圳",
                    }
                },
                # 必填参数列表：列出所有必须提供的参数名称
                "required": ["location"]
            },
        }
    }
]

# 用户提问 → 第1次调用模型 → 模型返回工具调用指令 → 执行工具函数 → 第2次调用模型 → 返回最终回答

messages = [
    {"role": "user", "content": "杭州的天气怎么样？"}
]

# 第一次调用
message = send_messages(messages)
print("模型返回:", message)

# 检查是否需要调用工具
if message.tool_calls:
    # 执行工具调用
    for tool_call in message.tool_calls:
        if tool_call.function.name == "get_weather":
            # 解析参数 把字符串的arguments 转换成 json字典
            args = json.loads(tool_call.function.arguments)
            location = args.get("location")
            # 调用自定义的工具函数
            weather_result = get_weather(location)  # 拿到了天气的内容

            # 将工具结果添加到消息历史
            messages.append(message)  # 添加模型的工具调用响应
            messages.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": weather_result
            })

    # 第二次调用,让模型根据工具结果生成最终回答
    final_message = send_messages(messages)
    print("最终回答:", final_message.content)
else:
    print("模型回答:", message.content)
