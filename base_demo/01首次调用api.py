import os
from openai import OpenAI

client = OpenAI(
    api_key=os.environ.get('DEEPSEEK_API_KEY'),  # DEEPSEEK_API_KEY配置到环境变量
    base_url="https://api.deepseek.com")

response = client.chat.completions.create(
    model="deepseek-v4-flash",
    messages=[
        {"role": "system", "content": "你是一个乐于助人的助手"},
        {"role": "user", "content": "你好"},
    ],
    stream=False,  # 是否流式返回响应
    reasoning_effort="high",  # 推理强度，默认medium，可选值：low、medium、high
    # 是否开启推理，默认关闭，开启后会返回推理过程   enabled/disabled
    extra_body={"thinking": {"type": "enabled"}}
)


print("推理：", response.choices[0].message.reasoning_content)


print("回答：", response.choices[0].message.content)
