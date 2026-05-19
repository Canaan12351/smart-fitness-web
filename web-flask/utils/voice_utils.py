"""
语音处理工具模块
"""
import base64


class VoiceProcessor:
    """语音处理器"""
    
    def __init__(self):
        """初始化语音处理器"""
        # 由于我们现在在前端使用Whisper Web进行语音识别，后端不再需要阿里云API
        pass
    
    def transcribe_audio(self, audio_data):
        """
        将音频数据转换为文字
        
        参数:
            audio_data: 音频数据（bytes）
        
        返回:
            str: 识别的文字
        """
        # 由于我们现在在前端使用Whisper Web进行语音识别，这里返回一个默认值
        # 实际项目中，前端会直接发送识别后的文字
        return "语音消息"
    
    def text_to_speech(self, text):
        """
        将文字转换为语音
        
        参数:
            text: 文字内容
        
        返回:
            bytes: 音频数据
        """
        try:
            import dashscope
            from dashscope.audio.tts_v2 import SpeechSynthesizer
            
            # 使用dashscope的语音合成服务
            synthesizer = SpeechSynthesizer()
            result = synthesizer.call(
                model='cosyvoice-3.0',
                text=text,
                voice='zh_female_qingxin',
                format='wav',
                sample_rate=24000
            )
            
            if result.status_code == 200:
                return result.audio
            else:
                print(f"语音合成失败: {result.message}")
                return None
        except Exception as e:
            print(f"语音合成错误: {str(e)}")
            return None