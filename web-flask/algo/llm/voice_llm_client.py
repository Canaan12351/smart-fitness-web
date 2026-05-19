"""
语音聊天LLM客户端 - 使用Qwen-VL-Plus处理健身和健康相关问题
"""
import dashscope
from dashscope import MultiModalConversation
from algo.llm.config import DASHSCOPE_API_KEY, QWEN_VL_MODEL


class VoiceLLMClient:
    """语音聊天LLM客户端"""
    
    def __init__(self):
        """初始化客户端"""
        dashscope.api_key = DASHSCOPE_API_KEY
        self.conversation_history = []
    
    def process_health_query(self, user_query):
        """
        处理健身和健康相关问题
        
        参数:
            user_query: 用户的问题
        
        返回:
            str: AI的回答
        """
        try:
            # 构建系统提示
            system_prompt = "你是一个专业的健身和健康顾问，专注于提供科学、实用的健身和健康建议。请根据用户的问题，提供详细、准确的回答。"
            
            # 构建用户消息
            user_message = {
                'role': 'user',
                'content': [{'text': user_query}]
            }
            
            # 添加到对话历史
            self.conversation_history.append(user_message)
            
            # 构建完整的消息列表
            messages = [
                {
                    'role': 'system',
                    'content': [{'text': system_prompt}]
                }
            ] + self.conversation_history
            
            # 调用API
            response = MultiModalConversation.call(
                model=QWEN_VL_MODEL,
                messages=messages
            )
            
            if response.status_code == 200:
                ai_response = response.output.choices[0].message.content[0]['text']
                
                # 添加AI回复到对话历史
                self.conversation_history.append({
                    'role': 'assistant',
                    'content': [{'text': ai_response}]
                })
                
                # 限制对话历史长度，避免超过API限制
                if len(self.conversation_history) > 10:
                    self.conversation_history = self.conversation_history[-10:]
                
                return ai_response
            else:
                return f"处理失败: {response.message}"
                
        except Exception as e:
            print(f"健康问题处理错误: {str(e)}")
            return f"处理过程出错: {str(e)}"
    
    def clear_history(self):
        """
        清除对话历史
        """
        self.conversation_history = []