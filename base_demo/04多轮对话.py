import os
from pprint import pprint

from openai import OpenAI
client = OpenAI(
    api_key=os.environ.get('DEEPSEEK_API_KEY'),
    base_url="https://api.deepseek.com")

# 第一轮对话
messages = [
    {"role": "system", "content": "你是一个乐于助人的助手"},
    {"role": "user", "content": "世界上最高的山是哪座？"}
]
response = client.chat.completions.create(
    model="deepseek-v4-flash",
    messages=messages
)

messages.append(response.choices[0].message)


print("--------------------------------")
# 第二轮对话
messages.append({"role": "user", "content": "第二高的是哪座？"})
response = client.chat.completions.create(
    model="deepseek-v4-flash",
    messages=messages
)

messages.append(response.choices[0].message)


# 第三轮对话
messages.append({"role": "user", "content": "我第一个问题问的是什么"})
response = client.chat.completions.create(
    model="deepseek-v4-flash",
    messages=messages
)

messages.append(response.choices[0].message)

print(f"最终答案：{response.choices[0].message.content}")


print("--------------------------------")

print(f"第三轮消息列表：{messages}")
