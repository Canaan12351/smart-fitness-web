"""
测试姿态分析大模型
"""
import os
import sys

# 添加web-flask目录到Python路径
sys.path.append(os.path.join(os.path.dirname(__file__), 'web-flask'))

from algo.llm.pose_llm_client import PoseLLMClient

# 测试大模型客户端
try:
    print("初始化PoseLLMClient...")
    client = PoseLLMClient()
    print("PoseLLMClient初始化成功")
    
    # 测试API连接
    print("测试API连接...")
    # 直接测试API连接，不使用图片
    import dashscope
    from dashscope import MultiModalConversation
    
    # 测试简单的文本对话
    messages = [
        {
            'role': 'user',
            'content': [
                {'text': '你好，测试连接'}
            ]
        }
    ]
    
    response = MultiModalConversation.call(
        model='qwen-vl-plus',
        messages=messages
    )
    
    print(f"API响应状态码: {response.status_code}")
    if response.status_code == 200:
        print("API连接成功！")
        content = response.output.choices[0].message.content
        if isinstance(content, list):
            for item in content:
                if 'text' in item:
                    print(f"API响应: {item['text'][:100]}...")
        else:
            print(f"API响应: {content[:100]}...")
    else:
        print(f"API连接失败: {response.message}")
        
except Exception as e:
    print(f"测试错误: {str(e)}")
    import traceback
    traceback.print_exc()
