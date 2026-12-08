import os
import json
from openai import OpenAI

client = OpenAI(
    api_key=os.environ.get('DEEPSEEK_API_KEY'),
    base_url="https://api.deepseek.com",
)


def send_messages(messages):
    """调用大模型"""
    response = client.chat.completions.create(
        model="deepseek-v4-flash",
        messages=messages,
        tools=tools,
        tool_choice="auto"  # 让模型自动决定是否调用工具
    )
    return response.choices[0].message


def get_weather(location):
    """模拟获取天气"""
    weather_data = {
        "杭州": "24℃ 晴",
        "北京": "18℃ 多云",
        "上海": "22℃ 小雨",
        "广州": "28℃ 晴",
        "深圳": "26℃ 多云"
    }
    return weather_data.get(location, f"{location} 天气未知，默认温度20℃")


def calculate(num1, operation, num2):
    """执行数学计算"""
    operations = {
        "add": lambda x, y: x + y,
        "subtract": lambda x, y: x - y,
        "multiply": lambda x, y: x * y,
        "divide": lambda x, y: x / y if y != 0 else "错误：除数不能为0"
    }

    if operation not in operations:
        return f"错误：不支持的运算类型 '{operation}'"

    result = operations[operation](num1, num2)
    return f"{num1} {operation} {num2} = {result}"


# 定义工具
tools = [
    # 天气查询工具
    {
        "type": "function",
        "function": {
            "name": "get_weather",
            "description": "获取指定地点的天气信息，用户需要先提供地点名称",
            "parameters": {
                "type": "object",
                "properties": {
                    "location": {
                        "type": "string",
                        "description": "城市名称，例如：杭州、北京",
                    }
                },
                "required": ["location"]
            },
        }
    },
    # 计算器工具
    {
        "type": "function",
        "function": {
            "name": "calculate",
            "description": "执行数学计算，支持加减乘除四则运算",
            "parameters": {
                "type": "object",
                "properties": {
                    "num1": {
                        "type": "number",
                        "description": "第一个操作数，可以是整数或小数"
                    },
                    "operation": {
                        "type": "string",
                        "description": "运算类型，可选值：add(加), subtract(减), multiply(乘), divide(除)",
                        "enum": ["add", "subtract", "multiply", "divide"]
                    },
                    "num2": {
                        "type": "number",
                        "description": "第二个操作数，可以是整数或小数"
                    }
                },
                "required": ["num1", "operation", "num2"]
            },
        }
    }
]

# ============ 测试天气查询 ============
print("=" * 50)
print("测试1: 查询天气")
print("=" * 50)

messages = [{"role": "user", "content": "杭州的天气怎么样？"}]
print(f"用户>\t {messages[0]['content']}")

# 第一次调用
message = send_messages(messages)

if message.tool_calls:
    # 执行工具调用
    for tool_call in message.tool_calls:
        messages.append(message)  # 添加模型的工具调用响应

        # 解析参数
        args = json.loads(tool_call.function.arguments)

        # 根据工具名称执行对应的函数
        if tool_call.function.name == "get_weather":
            location = args.get("location")
            result = get_weather(location)
            print(f"工具>\t 查询天气: {location} → {result}")
        elif tool_call.function.name == "calculate":
            num1 = args.get("num1")
            operation = args.get("operation")
            num2 = args.get("num2")
            result = calculate(num1, operation, num2)
            print(f"工具>\t 计算: {num1} {operation} {num2} → {result}")
        else:
            result = f"未知工具: {tool_call.function.name}"

        # 将工具结果添加到消息历史
        messages.append({
            "role": "tool",
            "tool_call_id": tool_call.id,
            "content": str(result)
        })

    # 第二次调用，让模型根据工具结果生成最终回答
    final_message = send_messages(messages)
    print(f"模型>\t {final_message.content}")
else:
    print(f"模型>\t {message.content}")

# ============ 测试计算器 ============
print("\n" + "=" * 50)
print("测试2: 数学计算")
print("=" * 50)

messages = [{"role": "user", "content": "帮我计算 15.5 乘以 3 等于多少？"}]
print(f"用户>\t {messages[0]['content']}")

# 第一次调用
message = send_messages(messages)

if message.tool_calls:
    # 执行工具调用
    for tool_call in message.tool_calls:
        messages.append(message)  # 添加模型的工具调用响应

        # 解析参数
        args = json.loads(tool_call.function.arguments)

        # 根据工具名称执行对应的函数
        if tool_call.function.name == "get_weather":
            location = args.get("location")
            result = get_weather(location)
            print(f"工具>\t 查询天气: {location} → {result}")
        elif tool_call.function.name == "calculate":
            num1 = args.get("num1")
            operation = args.get("operation")
            num2 = args.get("num2")
            result = calculate(num1, operation, num2)
            print(f"工具>\t 计算: {num1} {operation} {num2} → {result}")
        else:
            result = f"未知工具: {tool_call.function.name}"

        # 将工具结果添加到消息历史
        messages.append({
            "role": "tool",
            "tool_call_id": tool_call.id,
            "content": str(result)
        })

    # 第二次调用，让模型根据工具结果生成最终回答
    final_message = send_messages(messages)
    print(f"模型>\t {final_message.content}")
else:
    print(f"模型>\t {message.content}")
