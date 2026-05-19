"""
WebSocket服务 - 用于实时语音聊天
"""
from flask import Blueprint
from flask_socketio import SocketIO, emit
from algo.llm.voice_llm_client import VoiceLLMClient
from utils.voice_utils import VoiceProcessor

# 创建蓝图
websocket_bp = Blueprint('websocket', __name__)

# 全局实例
voice_llm_client = VoiceLLMClient()
voice_processor = VoiceProcessor()

# SocketIO实例
socketio = None

def init_socketio(app):
    """
    初始化SocketIO
    
    参数:
        app: Flask应用实例
    """
    global socketio
    socketio = SocketIO(app, cors_allowed_origins="*")
    
    # 注册事件处理函数
    @socketio.on('connect')
    def handle_connect():
        print('客户端已连接')
        emit('connected', {'message': '连接成功'})
    
    @socketio.on('disconnect')
    def handle_disconnect():
        print('客户端已断开连接')
    
    @socketio.on('voice_message')
    def handle_voice_message(data):
        """
        处理语音消息
        
        参数:
            data: 包含音频数据的字典
        """
        try:
            # 由于我们现在在前端使用Whisper Web进行语音识别，
            # 这里不再处理音频数据，而是直接使用前端发送的文字
            # 实际项目中，前端会直接发送识别后的文字
            text = data.get('text', '语音消息')
            
            # 调用LLM处理问题
            ai_response = voice_llm_client.process_health_query(text)
            
            # 生成语音响应
            print(f"Generating speech for response: {ai_response}")
            audio_response = voice_processor.text_to_speech(ai_response)
            print(f"Audio response generated: {audio_response is not None}")
            
            # 将音频数据转换为base64编码
            import base64
            audio_base64 = None
            if audio_response:
                print(f"Audio response length: {len(audio_response)}")
                audio_base64 = base64.b64encode(audio_response).decode('utf-8')
                print(f"Base64 audio length: {len(audio_base64)}")
            
            # 发送响应
            response_data = {
                'text': ai_response,
                'audio': audio_base64
            }
            print(f"Sending response: {response_data.keys()}")
            emit('ai_response', response_data)
            
        except Exception as e:
            print(f'WebSocket处理错误: {str(e)}')
            emit('error', {'message': f'处理过程出错: {str(e)}'})
    
    @socketio.on('text_message')
    def handle_text_message(data):
        """
        处理文字消息
        
        参数:
            data: 包含文字内容的字典
        """
        try:
            # 获取文字内容
            text = data.get('text')
            if not text:
                emit('error', {'message': '缺少文字内容'})
                return
            
            # 调用LLM处理问题
            ai_response = voice_llm_client.process_health_query(text)
            
            # 生成语音响应
            print(f"Generating speech for response: {ai_response}")
            audio_response = voice_processor.text_to_speech(ai_response)
            print(f"Audio response generated: {audio_response is not None}")
            
            # 将音频数据转换为base64编码
            import base64
            audio_base64 = None
            if audio_response:
                print(f"Audio response length: {len(audio_response)}")
                audio_base64 = base64.b64encode(audio_response).decode('utf-8')
                print(f"Base64 audio length: {len(audio_base64)}")
            
            # 发送响应
            response_data = {
                'text': ai_response,
                'audio': audio_base64
            }
            print(f"Sending response: {response_data.keys()}")
            emit('ai_response', response_data)
            
        except Exception as e:
            print(f'WebSocket处理错误: {str(e)}')
            emit('error', {'message': f'处理过程出错: {str(e)}'})
    
    @socketio.on('clear_history')
    def handle_clear_history():
        """
        清除对话历史
        """
        try:
            voice_llm_client.clear_history()
            emit('history_cleared', {'message': '历史记录已清除'})
        except Exception as e:
            print(f'清除历史记录错误: {str(e)}')
            emit('error', {'message': f'清除历史记录失败: {str(e)}'})
    
    return socketio