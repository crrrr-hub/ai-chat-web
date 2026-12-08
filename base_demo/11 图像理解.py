import base64
import os
from openai import OpenAI

client = OpenAI(
    api_key=os.environ.get('DEEPSEEK_API_KEY'),
    base_url="https://api.deepseek.com")

with open("images/dog.png", "rb") as f:
    b64 = base64.b64encode(f.read()).decode("utf-8")

print(b64)

response = client.chat.completions.create(
    model="deepseek-v4-flash-vision-exp",
    messages=[
        #  {"role": "user", "content": "你好"},
        {
            "role": "user",
            "content": [
                {"type": "text", "text": "这张图片里有什么？"},
                {
                    "type": "image_url",
                    "image_url": {"url": f"data:image/jpeg;base64,{b64}"},
                },
            ],
        }
    ],
)
print(response.choices[0].message.content)
