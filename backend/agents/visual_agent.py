"""
视觉分析Agent - 使用Gemini进行图像分析
"""
import json
import base64
import google.generativeai as genai
from typing import Dict, Optional
import mediapipe as mp
import cv2
import numpy as np


class GeminiVisualAgent:
    """基于Gemini的视觉分析Agent"""
    
    def __init__(self, api_key: str):
        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel('gemini-2.0-flash-exp')
        
        # 初始化MediaPipe用于姿态估计
        self.mp_pose = mp.solutions.pose
        self.pose = self.mp_pose.Pose(
            static_image_mode=True,
            model_complexity=2,
            enable_segmentation=False
        )
    
    def analyze(self, image_data: str, context: str = "") -> Dict:
        """
        分析图像
        
        Args:
            image_data: base64编码的图像数据（格式: data:image/jpeg;base64,xxx）
            context: 分析上下文（用户的需求描述）
        
        Returns:
            分析结果字典
        """
        
        prompt = f"""你是专业的时尚造型师和形象顾问。请仔细分析这张图片。

分析上下文：{context if context else "用户正在进行穿搭咨询"}

请从以下维度进行专业分析：

1. **人物身材分析**（如果图中有人）：
   - 体型分类（沙漏型、梨形、苹果型、矩形、倒三角等）
   - 身材比例特点
   - 优势和需要修饰的部位

2. **肤色分析**（如果能看到）：
   - 肤色色调（冷色调、暖色调、中性色调）
   - 适合的颜色系

3. **服装分析**（如果图中有服装）：
   - 服装类型（上衣、裤子、裙子、连衣裙等）
   - 颜色
   - 风格标签（休闲、正式、运动、优雅等）
   - 材质（如果能判断）
   - 版型特点

4. **整体评价**：
   - 当前穿搭的优点
   - 可以改进的地方
   - 专业建议

请以JSON格式输出，结构如下：
{{
  "has_person": true/false,
  "body_analysis": {{
    "body_type": "体型分类",
    "proportions": "比例描述",
    "strengths": ["优势1", "优势2"],
    "areas_to_enhance": ["需要修饰的部位1"]
  }},
  "skin_analysis": {{
    "tone": "色调",
    "suitable_colors": ["适合的颜色1", "颜色2"]
  }},
  "clothing": [
    {{
      "type": "服装类型",
      "color": "颜色",
      "style_tags": ["风格1", "风格2"],
      "material": "材质",
      "fit": "版型描述"
    }}
  ],
  "overall_assessment": {{
    "strengths": ["优点1", "优点2"],
    "improvements": ["改进建议1", "建议2"],
    "professional_advice": "详细的专业建议"
  }}
}}

如果图中没有相关信息，对应字段返回null或空数组。"""

        try:
            # 准备图像数据
            if image_data.startswith('data:image'):
                # 移除data URL前缀
                image_data = image_data.split(',')[1]
            
            # 解码base64
            image_bytes = base64.b64decode(image_data)
            
            # 调用Gemini
            response = self.model.generate_content(
                [prompt, {"mime_type": "image/jpeg", "data": image_bytes}],
                generation_config=genai.GenerationConfig(
                    response_mime_type="application/json",
                    temperature=0.3
                )
            )
            
            result = json.loads(response.text)
            
            # 尝试使用MediaPipe增强身材分析
            try:
                body_measurements = self._analyze_body_with_mediapipe(image_bytes)
                if body_measurements and result.get("body_analysis"):
                    result["body_analysis"]["measurements"] = body_measurements
            except Exception as e:
                print(f"[MediaPipe] 身材分析失败: {e}")
            
            return result
            
        except Exception as e:
            print(f"[视觉分析] 错误: {e}")
            return {
                "error": str(e),
                "has_person": False,
                "body_analysis": None,
                "skin_analysis": None,
                "clothing": [],
                "overall_assessment": {
                    "strengths": [],
                    "improvements": [],
                    "professional_advice": "抱歉，图像分析遇到问题，请重试。"
                }
            }
    
    def _analyze_body_with_mediapipe(self, image_bytes: bytes) -> Optional[Dict]:
        """使用MediaPipe分析身体比例"""
        try:
            # 将字节转换为numpy数组
            nparr = np.frombuffer(image_bytes, np.uint8)
            image = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
            
            # 转换为RGB
            image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
            
            # 处理图像
            results = self.pose.process(image_rgb)
            
            if not results.pose_landmarks:
                return None
            
            # 提取关键点
            landmarks = results.pose_landmarks.landmark
            
            # 计算身体比例
            # 肩宽
            left_shoulder = landmarks[self.mp_pose.PoseLandmark.LEFT_SHOULDER]
            right_shoulder = landmarks[self.mp_pose.PoseLandmark.RIGHT_SHOULDER]
            shoulder_width = abs(right_shoulder.x - left_shoulder.x)
            
            # 腰部宽度（近似）
            left_hip = landmarks[self.mp_pose.PoseLandmark.LEFT_HIP]
            right_hip = landmarks[self.mp_pose.PoseLandmark.RIGHT_HIP]
            hip_width = abs(right_hip.x - left_hip.x)
            
            # 身体高度
            nose = landmarks[self.mp_pose.PoseLandmark.NOSE]
            left_ankle = landmarks[self.mp_pose.PoseLandmark.LEFT_ANKLE]
            body_height = abs(left_ankle.y - nose.y)
            
            return {
                "shoulder_to_hip_ratio": round(shoulder_width / hip_width, 2) if hip_width > 0 else None,
                "relative_shoulder_width": round(shoulder_width, 3),
                "relative_hip_width": round(hip_width, 3),
                "relative_height": round(body_height, 3)
            }
            
        except Exception as e:
            print(f"[MediaPipe] 处理失败: {e}")
            return None
