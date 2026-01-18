"""
意图分类器 - 判断用户语音是否需要视觉分析
"""
import json
import google.generativeai as genai
from typing import Dict, List


class IntentClassifier:
    """基于规则的意图分类器（快速、零成本）"""
    
    # 需要视觉分析的关键词
    VISUAL_KEYWORDS = {
        "看": ["看看", "看一下", "你看", "帮我看", "看这"],
        "展示": ["展示", "给你看", "这是", "这件", "这条", "这套"],
        "试穿": ["试穿", "穿上", "穿好了", "换上", "穿着"],
        "搭配": ["搭配", "配", "怎么样", "合适吗", "好看吗"],
        "身材": ["身材", "体型", "身形", "比例"],
        "颜色": ["颜色", "色调", "肤色", "显白", "显黑"],
    }
    
    # 不需要视觉分析的关键词
    TEXT_KEYWORDS = {
        "询问": ["为什么", "怎么", "什么", "哪里", "如何"],
        "确认": ["好的", "明白", "知道了", "谢谢", "了解"],
        "场合": ["婚礼", "面试", "约会", "聚会", "上班", "参加"],
    }
    
    def classify(self, text: str) -> Dict:
        """分类用户意图"""
        text = text.lower()
        
        visual_score = 0
        text_score = 0
        
        # 计算视觉关键词得分
        for category, keywords in self.VISUAL_KEYWORDS.items():
            for keyword in keywords:
                if keyword in text:
                    visual_score += 1
        
        # 计算文本关键词得分
        for category, keywords in self.TEXT_KEYWORDS.items():
            for keyword in keywords:
                if keyword in text:
                    text_score += 1
        
        # 判断
        needs_visual = visual_score > text_score
        
        return {
            "needs_visual": needs_visual,
            "confidence": max(visual_score, text_score) / (visual_score + text_score + 1),
            "reason": f"视觉得分:{visual_score}, 文本得分:{text_score}"
        }


class GeminiIntentClassifier:
    """基于Gemini的智能意图分类器（更准确，成本极低）"""
    
    def __init__(self, api_key: str):
        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel('gemini-2.0-flash-exp')
    
    def classify(self, text: str, conversation_history: List[Dict]) -> Dict:
        """智能分类用户意图"""
        
        # 只保留最近3轮对话作为上下文
        recent_history = conversation_history[-3:] if len(conversation_history) > 3 else conversation_history
        
        prompt = f"""你是一个意图分类器。判断用户的这句话是否需要视觉分析（看视频画面）。

对话历史：
{json.dumps(recent_history, ensure_ascii=False, indent=2)}

用户最新输入："{text}"

需要视觉分析的情况：
1. 用户要展示衣服、身材、穿搭效果
2. 用户询问"怎么样"、"好看吗"等需要看到画面才能回答的问题
3. 用户说"你看"、"看看这个"等明确要求

不需要视觉分析的情况：
1. 用户在描述场合、需求
2. 用户在询问原因、建议
3. 用户在确认、感谢

请以JSON格式输出：
{{
  "needs_visual": true/false,
  "confidence": 0.0-1.0,
  "reason": "简短说明"
}}"""
        
        try:
            response = self.model.generate_content(
                prompt,
                generation_config=genai.GenerationConfig(
                    response_mime_type="application/json",
                    temperature=0.2
                )
            )
            
            result = json.loads(response.text)
            return result
            
        except Exception as e:
            print(f"[意图分类] Gemini调用失败，降级到规则引擎: {e}")
            # 降级到规则引擎
            return IntentClassifier().classify(text)
