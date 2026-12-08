import os

from openai import OpenAI
client = OpenAI(
    api_key=os.environ.get('DEEPSEEK_API_KEY'),
    base_url="https://api.deepseek.com",
)


# # 定义工具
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
                        "description": "城市和省份，例如：杭州市，浙江省",
                    }
                },
                # 必填参数列表：列出所有必须提供的参数名称
                "required": ["location"]
            },
        }
    }
]

# 把调用大模型封装成方法


def send_messages(messages):
    response = client.chat.completions.create(
        model="deepseek-v4-flash",
        messages=messages,
        tools=tools
    )
    return response.choices[0].message


# """
# 用户提问 → 模型决定调用工具 → 代码执行工具 → 结果返回模型 → 模型生成最终答案
#    ↓              ↓              ↓            ↓              ↓
# "杭州天气？"  tool_calls   调用API得24℃   role:tool    "杭州今天24℃"
# """

# """
# 实际上，模型确实能够自己决定如何调用工具，但这段代码是在手动模拟整个调用流程，而不是让模型自动完成
# """
messages = [{"role": "user", "content": "杭州的天气怎么样？"}]
message = send_messages(messages)

"""
{
  "role": "assistant",
  "content": "",
  "refusal": null,
  "annotations": null,
  "audio": null,
  "function_call": null,
  "tool_calls": [
    {
      "id": "call_00_TewG0FYtEpohjVJf1omm2603",
      "type": "function",
      "function": {
        "name": "get_weather",
        "arguments": "{\"location\": \"杭州市，浙江省\"}"
      },
      "index": 0
    }
  ],
  "reasoning_content": "The user is asking about the weather in Hangzhou. Let me get the weather for Hangzhou."
}
"""
# print(f"用户>\t {messages[0]['content']}")

tool = message.tool_calls[0]
print(
    f"工具 {tool.function.name}，参数为 {tool.function.arguments}")

# 调用自定义的方法返回接口

# print("--------------------")
# print(message)

messages.append(message)

messages.append(
    {"role": "tool", "tool_call_id": tool.id, "content": "今天的天气是34℃"})
message = send_messages(messages)
print(f"最终的内容>\t {message.content}")
