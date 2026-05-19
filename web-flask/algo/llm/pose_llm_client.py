"""
姿态分析LLM客户端 - 使用Qwen-VL-Plus进行动作分析
"""
import base64
import dashscope
from dashscope import MultiModalConversation
from algo.llm.config import DASHSCOPE_API_KEY, QWEN_VL_MODEL
from algo.pose.action_config import get_action_name


class PoseLLMClient:
    """姿态分析LLM客户端"""
    
    def __init__(self):
        """初始化客户端"""
        dashscope.api_key = DASHSCOPE_API_KEY
        
    def encode_image(self, image_path):
        """
        将图片编码为base64
        
        参数:
            image_path: 图片路径
        
        返回:
            base64编码的图片字符串
        """
        with open(image_path, 'rb') as f:
            image_data = f.read()
            base64_image = base64.b64encode(image_data).decode('utf-8')
            return f"data:image/jpeg;base64,{base64_image}"
    
    def analyze_pose(self, image_path, action_type, angle, keypoints=None):
        """
        分析健身动作
        
        参数:
            image_path: 图片路径
            action_type: 动作类型
            angle: 关键角度
            keypoints: 关键点数据（可选）
        
        返回:
            dict: {
                'analysis': 分析结果文本,
                'is_standard': 是否标准 (True/False),
                'suggestions': 改进建议
            }
        """
        try:
            # 构建提示词
            action_name = get_action_name(action_type)
            
            prompt = f"""请分析这张{action_name}健身动作的图片，并给出专业评价：

1. 当前关键角度: {int(angle)}度
2. 动作类型: {action_name}

请从以下几个方面进行分析：
- 动作姿态是否标准
- 身体各部位的位置是否正确
- 是否存在安全隐患
- 具体的改进建议

请用简洁、专业的语言回答，控制在200字以内。"""

            # 编码图片
            image_base64 = self.encode_image(image_path)
            
            # 调用API
            messages = [
                {
                    'role': 'user',
                    'content': [
                        {'image': image_base64},
                        {'text': prompt}
                    ]
                }
            ]
            
            response = MultiModalConversation.call(
                model=QWEN_VL_MODEL,
                messages=messages
            )
            
            if response.status_code == 200:
                analysis_text = response.output.choices[0].message.content[0]['text']
                
                # 简单判断是否标准（基于关键词）
                is_standard = self._judge_standard(analysis_text)
                
                return {
                    'analysis': analysis_text,
                    'is_standard': is_standard,
                    'suggestions': analysis_text
                }
            else:
                return {
                    'analysis': f"分析失败: {response.message}",
                    'is_standard': None,
                    'suggestions': ""
                }
                
        except Exception as e:
            print(f"LLM分析错误: {str(e)}")
            return {
                'analysis': f"分析过程出错: {str(e)}",
                'is_standard': None,
                'suggestions': ""
            }
    
    def _judge_standard(self, analysis_text):
        """
        根据分析文本判断动作是否标准
        
        参数:
            analysis_text: 分析文本
        
        返回:
            True: 标准, False: 不标准, None: 无法判断
        """
        # 标准动作的关键词
        standard_keywords = ['标准', '正确', '规范', '良好', '到位', '准确']
        
        # 不标准动作的关键词
        non_standard_keywords = ['不标准', '不正确', '错误', '问题', '注意', '改进', '调整']
        
        # 统计关键词出现次数
        standard_count = sum(1 for keyword in standard_keywords if keyword in analysis_text)
        non_standard_count = sum(1 for keyword in non_standard_keywords if keyword in analysis_text)
        
        if standard_count > non_standard_count:
            return True
        elif non_standard_count > standard_count:
            return False
        else:
            return None
