import os
import json
from openai import OpenAI

client = OpenAI(
    api_key=os.environ.get('DEEPSEEK_API_KEY'),
    base_url="https://api.deepseek.com",
)

# 工具函数定义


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


# 工具定义
tools = [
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

# 工具执行映射
tool_functions = {
    "get_weather": get_weather,
    "calculate": calculate
}


def execute_tool_call(tool_call):
    """执行单个工具调用"""
    args = json.loads(tool_call.function.arguments)  # {"location": "杭州"}
    func = tool_functions.get(tool_call.function.name)

    if not func:
        return f"未知工具: {tool_call.function.name}"

    # 动态调用函数
    return func(**args)  # get_weather(location='杭州')


def ask_question(question, verbose=False):
    """
    统一的提问接口

    Args:
        question: 用户问题（字符串）
        verbose: 是否打印详细执行过程

    Returns:
        str: 模型的最终回答
    """
    messages = [{"role": "user", "content": question}]

    if verbose:
        print(f"用户>\t {question}")

    # 第一次调用
    message = client.chat.completions.create(
        model="deepseek-v4-flash",
        messages=messages,
        tools=tools,
        tool_choice="auto"
    ).choices[0].message

    # 如果模型需要调用工具
    if message.tool_calls:
        messages.append(message)

        for tool_call in message.tool_calls:
            # 执行工具
            result = execute_tool_call(tool_call)

            if verbose:
                func_name = tool_call.function.name
                args = json.loads(tool_call.function.arguments)
                print(f"工具>\t {func_name}: {args} → {result}")

            # 添加工具结果
            messages.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": str(result)
            })

        # 第二次调用，获取最终回答
        final_message = client.chat.completions.create(
            model="deepseek-v4-flash",
            messages=messages,
            tools=tools,
            tool_choice="auto"
        ).choices[0].message

        return final_message.content
    else:
        return message.content


# verbose=True 是一个控制参数，用来决定是否打印详细的执行过程
# ============ 使用示例 ============
if __name__ == "__main__":
    # 测试1: 查询天气
    print("=" * 50)
    print("测试1: 查询天气")
    print("=" * 50)
    answer = ask_question("杭州的天气怎么样？", verbose=True)
    print(f"模型>\t {answer}")

    # 测试2: 数学计算
    print("\n" + "=" * 50)
    print("测试2: 数学计算")
    print("=" * 50)
    answer = ask_question("帮我计算 15.5 乘以 3 等于多少？", verbose=True)
    print(f"模型>\t {answer}")

    # 测试3: 连续提问（不需要关心底层）
    print("\n" + "=" * 50)
    print("测试3: 连续提问")
    print("=" * 50)

    questions = [
        "北京天气怎么样？",
        "100 除以 4 等于多少？",
        "广州天气和上海天气哪个更热？"
    ]

    for q in questions:
        print(f"\n用户>\t {q}")
        answer = ask_question(q)
        print(f"模型>\t {answer}")
