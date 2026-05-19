"""
语音聊天API路由
"""
from flask import Blueprint, request, jsonify, send_file
import io
from algo.llm.voice_llm_client import VoiceLLMClient
from utils.voice_utils import VoiceProcessor

# 创建蓝图
voice_bp = Blueprint('voice', __name__)

# 全局实例
voice_llm_client = VoiceLLMClient()
voice_processor = VoiceProcessor()


@voice_bp.route('/api/voice/chat', methods=['POST'])
def voice_chat():
    """
    语音聊天API
    
    接收音频数据，转换为文字，调用LLM处理，然后转换为语音返回
    """
    try:
        # 检查是否有音频文件
        if 'audio' not in request.files:
            return jsonify({
                'code': 400,
                'message': '缺少音频文件',
                'data': None
            })
        
        # 获取音频文件
        audio_file = request.files['audio']
        audio_data = audio_file.read()
        
        # 语音转文字
        text = voice_processor.transcribe_audio(audio_data)
        
        if '识别失败' in text or '处理过程出错' in text:
            return jsonify({
                'code': 400,
                'message': text,
                'data': None
            })
        
        # 调用LLM处理问题
        ai_response = voice_llm_client.process_health_query(text)
        
        # 文字转语音
        audio_response = voice_processor.text_to_speech(ai_response)
        
        if audio_response is None:
            return jsonify({
                'code': 400,
                'message': '语音合成失败',
                'data': None
            })
        
        # 返回音频数据
        return send_file(
            io.BytesIO(audio_response),
            mimetype='audio/wav',
            as_attachment=False
        )
        
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': f'处理错误: {str(e)}',
            'data': None
        })


@voice_bp.route('/api/voice/text-chat', methods=['POST'])
def text_chat():
    """
    文字聊天API
    
    接收文字问题，调用LLM处理，返回文字回答
    """
    try:
        # 获取请求数据
        data = request.get_json()
        if not data or 'query' not in data:
            return jsonify({
                'code': 400,
                'message': '缺少查询参数',
                'data': None
            })
        
        # 调用LLM处理问题
        query = data['query']
        ai_response = voice_llm_client.process_health_query(query)
        
        return jsonify({
            'code': 200,
            'message': 'success',
            'data': {
                'response': ai_response
            }
        })
        
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': f'处理错误: {str(e)}',
            'data': None
        })


@voice_bp.route('/api/voice/clear-history', methods=['POST'])
def clear_history():
    """
    清除对话历史
    """
    try:
        voice_llm_client.clear_history()
        return jsonify({
            'code': 200,
            'message': 'success',
            'data': None
        })
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': f'处理错误: {str(e)}',
            'data': None
        })