import os
from openai import OpenAI

client = OpenAI(
    api_key=os.environ.get('DEEPSEEK_API_KEY'),
    base_url="https://api.deepseek.com")

response = client.chat.completions.create(
    model="deepseek-v4-flash",
    messages=[
        {"role": "system", "content": "你是一个乐于助人的助手"},
        {"role": "user", "content": "你好"},
    ],
    stream=True,  # 是否流式返回响应
    reasoning_effort="high",  # 推理强度，默认medium，可选值：low、medium、high
    extra_body={"thinking": {"type": "enabled"}}  # 是否开启推理，默认关闭，开启后会返回推理过程
)
# 定义一个变量，用于标记推理是否完成
reasoning_complete = False

for chunk in response:

    if chunk.choices[0].delta.reasoning_content:  # 推理内容
        reasoning_content = chunk.choices[0].delta.reasoning_content
        if reasoning_content:
            if not reasoning_complete:
                print("\n🧠 推理过程：")
                reasoning_complete = True
            print(reasoning_content, end='', flush=True)
    else:  # 回答内容
        content = chunk.choices[0].delta.content
        if content:
            if reasoning_complete:
                print("\n\n" + "="*40)
                print("✨ 回答：")
                print("="*40 + "\n")
                reasoning_complete = False  # 标记已回答开始
            print(content, end='', flush=True)
