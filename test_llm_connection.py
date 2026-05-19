"""
测试大模型连接
"""
import dashscope
from dashscope import MultiModalConversation

# 设置API密钥
api_key = 'sk-4824e03fb8a143aea0712a67777a3186'
dashscope.api_key = api_key

try:
    # 测试简单的文本对话
    messages = [
        {
            'role': 'user',
            'content': [
                {'text': '你好，测试连接'}
            ]
        }
    ]
    
    print("正在连接大模型...")
    response = MultiModalConversation.call(
        model='qwen-vl-plus',
        messages=messages
    )
    
    print(f"响应状态码: {response.status_code}")
    if response.status_code == 200:
        print("连接成功！")
        # 避免编码问题，只打印部分内容
        content = response.output.choices[0].message.content
        if isinstance(content, list):
            for item in content:
                if 'text' in item:
                    text = item['text']
                    # 只打印前100个字符
                    print(f"响应内容: {text[:100]}...")
        else:
            print(f"响应内容: {content[:100]}...")
    else:
        print(f"错误信息: {response.message}")
        
except Exception as e:
    print(f"连接错误: {str(e)}")
    import traceback
    traceback.print_exc()
