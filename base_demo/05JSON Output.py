"""
在很多场景下，用户需要让模型严格按照 JSON 格式来输出，以实现输出的结构化，便于后续逻辑进行解析。

DeepSeek 提供了 JSON Output 功能，来确保模型输出合法的 JSON 字符串。

"""
import json
import os
from openai import OpenAI

client = OpenAI(
    api_key=os.environ.get('DEEPSEEK_API_KEY'),
    base_url="https://api.deepseek.com",
)

system_prompt = """
用户将提供一些考试文本。请解析出"问题"和"答案"，并以 JSON 格式输出。

示例输入：
世界上最高的山峰是哪座？珠穆朗玛峰。

示例 JSON 输出：
{
    "question": "世界上最高的山峰是哪座？",
    "answer": "珠穆朗玛峰"
}
"""

user_prompt = "世界上最长的河流是哪条？尼罗河。"

messages = [
    {"role": "system", "content": system_prompt},
    {"role": "user", "content": user_prompt}
]

response = client.chat.completions.create(
    model="deepseek-v4-flash",
    messages=messages,
    response_format={  # 设置响应格式为 JSON
        'type': 'json_object'
    }
)

print(json.loads(response.choices[0].message.content))
