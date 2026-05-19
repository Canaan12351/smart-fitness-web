"""
饮食分析LLM客户端 - 使用Qwen-VL-Plus进行食物识别和营养分析
"""
import base64
import dashscope
from dashscope import MultiModalConversation
from algo.llm.config import DASHSCOPE_API_KEY, QWEN_VL_MODEL
import re


class DietLLMClient:
    """饮食分析LLM客户端"""
    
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
    
    def analyze_food(self, image_path, fitness_goal=None):
        """
        分析食物图片
        
        参数:
            image_path: 图片路径
            fitness_goal: 健身目标（减脂、增肌等）
        
        返回:
            dict: {
                'food_name': 食物名称,
                'calories': 卡路里,
                'protein': 蛋白质(g),
                'carbs': 碳水化合物(g),
                'fat': 脂肪(g),
                'analysis': 分析结果,
                'is_recommended': 是否推荐
            }
        """
        try:
            # 构建提示词
            if fitness_goal:
                prompt = f"""请识别图片中的食物，并提供详细的营养成分分析。

健身目标: {fitness_goal}

请提供以下信息：
1. 食物名称
2. 估计的营养成分：
   - 热量（卡路里/kcal）
   - 蛋白质（克/g）
   - 碳水化合物（克/g）
   - 脂肪（克/g）
3. 根据健身目标，评估这个食物是否推荐
4. 简短的饮食建议

请用以下格式回答：
食物名称：xxx
热量：xxx kcal
蛋白质：xxx g
碳水化合物：xxx g
脂肪：xxx g
推荐指数：推荐/不推荐
建议：xxx"""
            else:
                prompt = """请识别图片中的食物，并提供详细的营养成分分析。

请提供以下信息：
1. 食物名称
2. 估计的营养成分：
   - 热量（卡路里/kcal）
   - 蛋白质（克/g）
   - 碳水化合物（克/g）
   - 脂肪（克/g）
3. 简短的营养评价

请用以下格式回答：
食物名称：xxx
热量：xxx kcal
蛋白质：xxx g
碳水化合物：xxx g
脂肪：xxx g
评价：xxx"""
            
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
                
                # 解析营养成分
                nutrition_data = self._parse_nutrition(analysis_text)
                
                return nutrition_data
            else:
                return {
                    'food_name': '识别失败',
                    'calories': 0,
                    'protein': 0,
                    'carbs': 0,
                    'fat': 0,
                    'analysis': f"分析失败: {response.message}",
                    'is_recommended': None
                }
                
        except Exception as e:
            print(f"食物分析错误: {str(e)}")
            return {
                'food_name': '分析出错',
                'calories': 0,
                'protein': 0,
                'carbs': 0,
                'fat': 0,
                'analysis': f"分析过程出错: {str(e)}",
                'is_recommended': None
            }
    
    def _parse_nutrition(self, analysis_text):
        """
        解析营养成分文本
        
        参数:
            analysis_text: 分析文本
        
        返回:
            dict: 营养成分数据
        """
        result = {
            'food_name': '未知食物',
            'calories': 0,
            'protein': 0,
            'carbs': 0,
            'fat': 0,
            'analysis': analysis_text,
            'is_recommended': None
        }
        
        # 提取食物名称
        food_match = re.search(r'食物名称[：:]\s*([^\n]+)', analysis_text)
        if food_match:
            result['food_name'] = food_match.group(1).strip()
        
        # 提取热量
        cal_match = re.search(r'热量[：:]\s*(\d+(?:\.\d+)?)', analysis_text)
        if cal_match:
            result['calories'] = float(cal_match.group(1))
        
        # 提取蛋白质
        protein_match = re.search(r'蛋白质[：:]\s*(\d+(?:\.\d+)?)', analysis_text)
        if protein_match:
            result['protein'] = float(protein_match.group(1))
        
        # 提取碳水化合物
        carbs_match = re.search(r'碳水化合物[：:]\s*(\d+(?:\.\d+)?)', analysis_text)
        if carbs_match:
            result['carbs'] = float(carbs_match.group(1))
        
        # 提取脂肪
        fat_match = re.search(r'脂肪[：:]\s*(\d+(?:\.\d+)?)', analysis_text)
        if fat_match:
            result['fat'] = float(fat_match.group(1))
        
        # 判断是否推荐
        if '推荐' in analysis_text and '不推荐' not in analysis_text:
            result['is_recommended'] = 1
        elif '不推荐' in analysis_text:
            result['is_recommended'] = 0
        
        return result
    
    def generate_diet_plan(self, fitness_goal, current_weight, target_weight, age=None, gender=None):
        """
        生成饮食计划
        
        参数:
            fitness_goal: 健身目标
            current_weight: 当前体重
            target_weight: 目标体重
            age: 年龄
            gender: 性别
        
        返回:
            dict: {
                'plan_content': 饮食计划内容,
                'daily_calories': 每日建议卡路里
            }
        """
        try:
            # 构建提示词
            prompt = f"""请为以下用户制定一个7天的饮食计划：

健身目标：{fitness_goal}
当前体重：{current_weight} kg
目标体重：{target_weight} kg"""
            
            if age:
                prompt += f"\n年龄：{age}岁"
            if gender is not None:
                gender_text = "男" if gender == 1 else "女"
                prompt += f"\n性别：{gender_text}"
            
            prompt += """

请提供：
1. 每日建议摄入的总卡路里
2. 详细的7天饮食计划（包括早餐、午餐、晚餐和加餐）
3. 营养搭配建议
4. 注意事项

请用清晰、易懂的格式呈现。"""
            
            # 调用API
            messages = [
                {
                    'role': 'user',
                    'content': [{'text': prompt}]
                }
            ]
            
            response = MultiModalConversation.call(
                model=QWEN_VL_MODEL,
                messages=messages
            )
            
            if response.status_code == 200:
                plan_text = response.output.choices[0].message.content[0]['text']
                
                # 提取每日卡路里
                daily_calories = self._extract_daily_calories(plan_text)
                
                return {
                    'plan_content': plan_text,
                    'daily_calories': daily_calories
                }
            else:
                return {
                    'plan_content': f"生成失败: {response.message}",
                    'daily_calories': 2000
                }
                
        except Exception as e:
            print(f"饮食计划生成错误: {str(e)}")
            return {
                'plan_content': f"生成过程出错: {str(e)}",
                'daily_calories': 2000
            }
    
    def _extract_daily_calories(self, plan_text):
        """
        从计划文本中提取每日卡路里
        
        参数:
            plan_text: 计划文本
        
        返回:
            每日卡路里数值
        """
        # 尝试提取卡路里数值
        cal_match = re.search(r'(\d+)\s*(?:kcal|卡路里|千卡)', plan_text)
        if cal_match:
            return int(cal_match.group(1))
        
        return 2000  # 默认值
