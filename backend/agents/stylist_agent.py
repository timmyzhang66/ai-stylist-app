"""
主穿搭助手Agent - 协调所有子Agent
"""
import json
import time
import google.generativeai as genai
from typing import Dict, Optional
from .intent_classifier import IntentClassifier, GeminiIntentClassifier
from .visual_agent import GeminiVisualAgent
from .session_manager import SessionManager, SessionState


class KeyFrameCapture:
    """关键帧捕获控制器"""
    
    def __init__(self, min_interval: float = 2.0):
        self.last_capture_time = 0
        self.min_interval = min_interval  # 最小捕获间隔（秒）
    
    def should_capture(self, needs_visual: bool) -> bool:
        """判断是否应该捕获当前帧"""
        current_time = time.time()
        
        # 如果不需要视觉分析，直接返回False
        if not needs_visual:
            return False
        
        # 防止频繁捕获（防抖）
        if current_time - self.last_capture_time < self.min_interval:
            print(f"[防抖] 距离上次捕获不足{self.min_interval}秒，跳过")
            return False
        
        # 更新时间戳
        self.last_capture_time = current_time
        return True


class StylistAgent:
    """主穿搭助手Agent"""
    
    def __init__(self, api_key: str, use_gemini_intent: bool = False):
        """
        初始化穿搭助手
        
        Args:
            api_key: Google API密钥
            use_gemini_intent: 是否使用Gemini进行意图分类（更准确但有成本）
        """
        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel('gemini-2.0-flash-exp')
        
        # 初始化子组件
        if use_gemini_intent:
            self.intent_classifier = GeminiIntentClassifier(api_key)
        else:
            self.intent_classifier = IntentClassifier()
        
        self.visual_agent = GeminiVisualAgent(api_key)
        self.key_frame_capture = KeyFrameCapture(min_interval=2.0)
        self.session_manager = SessionManager()
    
    async def process_message(
        self,
        user_id: str,
        message: str,
        video_frame: Optional[str] = None
    ) -> Dict:
        """
        处理用户消息
        
        Args:
            user_id: 用户ID
            message: 用户消息文本
            video_frame: base64编码的视频帧（可选）
        
        Returns:
            回复字典，包含text和metadata
        """
        
        session = self.session_manager.get_session(user_id)
        start_time = time.time()
        
        # 步骤1：意图分类
        self.session_manager.update_state(user_id, SessionState.VOICE_PROCESSING)
        
        conversation_history = self.session_manager.get_conversation_history(user_id, last_n=5)
        intent = self.intent_classifier.classify(message, conversation_history)
        
        print(f"[意图] 用户: {message[:30]}... | 需要视觉: {intent['needs_visual']}")
        
        # 步骤2：判断是否需要视觉分析
        visual_result = None
        if intent["needs_visual"] and video_frame:
            # 检查是否应该捕获（防抖）
            if self.key_frame_capture.should_capture(True):
                self.session_manager.update_state(user_id, SessionState.ANALYZING)
                
                # 调用视觉分析
                print(f"[视觉] 开始分析...")
                visual_result = self.visual_agent.analyze(video_frame, message)
                
                # 保存分析结果
                self.session_manager.add_visual_analysis(user_id, visual_result)
                print(f"[视觉] 分析完成")
            else:
                print(f"[视觉] 跳过分析（防抖）")
        
        # 步骤3：生成回复
        self.session_manager.update_state(user_id, SessionState.GENERATING)
        
        if visual_result:
            response = await self._generate_response_with_visual(
                user_id, message, visual_result
            )
        else:
            response = await self._generate_response_without_visual(
                user_id, message
            )
        
        # 步骤4：更新对话历史
        self.session_manager.add_message(user_id, "user", message)
        self.session_manager.add_message(user_id, "assistant", response["text"])
        
        # 步骤5：回到待机状态
        self.session_manager.update_state(user_id, SessionState.IDLE)
        
        # 添加性能指标
        response["metadata"] = {
            "processing_time": time.time() - start_time,
            "used_visual_analysis": visual_result is not None,
            "intent": intent
        }
        
        return response
    
    async def _generate_response_with_visual(
        self,
        user_id: str,
        user_message: str,
        visual_analysis: Dict
    ) -> Dict:
        """生成包含视觉分析的回复"""
        
        conversation_history = self.session_manager.get_conversation_history(user_id, last_n=5)
        
        # 构建对话历史字符串
        history_str = "\n".join([
            f"{msg['role']}: {msg['content']}"
            for msg in conversation_history
        ])
        
        prompt = f"""你是一位专业、温暖、时尚的AI穿搭顾问。你的名字是"小搭"。

对话历史：
{history_str}

用户刚才说："{user_message}"

视觉分析结果：
{json.dumps(visual_analysis, ensure_ascii=False, indent=2)}

请生成一个专业、友好、有温度的回复。要求：
1. 语气自然、亲切，像朋友聊天一样
2. 基于视觉分析给出具体、可操作的建议
3. 如果发现亮点要真诚地夸赞
4. 如果有改进空间要委婉地提出
5. 适当引导用户下一步操作

以JSON格式输出：
{{
  "text": "回复文本（自然的对话，不要太正式）",
  "suggestions": ["具体建议1", "具体建议2"],
  "next_action": "建议用户下一步做什么（可选）"
}}"""
        
        try:
            response = self.model.generate_content(
                prompt,
                generation_config=genai.GenerationConfig(
                    response_mime_type="application/json",
                    temperature=0.7
                )
            )
            
            return json.loads(response.text)
        
        except Exception as e:
            print(f"[生成回复] 错误: {e}")
            return {
                "text": "抱歉，我现在有点卡顿，能再说一遍吗？",
                "suggestions": [],
                "next_action": None
            }
    
    async def _generate_response_without_visual(
        self,
        user_id: str,
        user_message: str
    ) -> Dict:
        """生成纯文本回复（不需要视觉分析）"""
        
        conversation_history = self.session_manager.get_conversation_history(user_id, last_n=5)
        recent_visual = self.session_manager.get_recent_visual_analysis(user_id)
        
        # 构建对话历史字符串
        history_str = "\n".join([
            f"{msg['role']}: {msg['content']}"
            for msg in conversation_history
        ])
        
        prompt = f"""你是一位专业、温暖、时尚的AI穿搭顾问。你的名字是"小搭"。

对话历史：
{history_str}

用户刚才说："{user_message}"

最近的视觉分析（如果有）：
{json.dumps(recent_visual, ensure_ascii=False, indent=2) if recent_visual else "暂无"}

请生成一个专业、友好、有温度的回复。要求：
1. 语气自然、亲切
2. 基于对话历史和之前的分析（如果有）给出建议
3. 如果用户在描述需求，要表示理解并引导展示
4. 如果用户在询问问题，要给出专业解答

以JSON格式输出：
{{
  "text": "回复文本",
  "next_action": "建议用户下一步做什么（可选）"
}}"""
        
        try:
            response = self.model.generate_content(
                prompt,
                generation_config=genai.GenerationConfig(
                    response_mime_type="application/json",
                    temperature=0.7
                )
            )
            
            return json.loads(response.text)
        
        except Exception as e:
            print(f"[生成回复] 错误: {e}")
            return {
                "text": "我在听，请继续说～",
                "next_action": None
            }
