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


for chunk in response:
    # chunk.choices[0].delta.reasoning_content  思考的内容 一次输出一小块
    # chunk.choices[0].delta.content  获取的就是回答的内容

    if chunk.choices[0].delta.reasoning_content:  # 推理内容
        reasoning_content = chunk.choices[0].delta.reasoning_content
        if reasoning_content:
            # flush=True 表示立即输出，不缓存
            print(reasoning_content, end='', flush=True)

    else:  # 回答内容
        content = chunk.choices[0].delta.content
        if content:
            print(content, end='', flush=True)
