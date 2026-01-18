"""
会话管理器 - 管理用户会话状态
"""
import time
from typing import Dict, List, Optional
from enum import Enum


class SessionState(str, Enum):
    """会话状态枚举"""
    IDLE = "IDLE"                           # 待机
    VOICE_PROCESSING = "VOICE_PROCESSING"   # 语音处理中
    ANALYZING = "ANALYZING"                 # 视频分析中
    CHATTING = "CHATTING"                   # 纯对话
    GENERATING = "GENERATING"               # 生成回复中


class SessionManager:
    """会话管理器"""
    
    def __init__(self):
        self.sessions: Dict[str, Dict] = {}
    
    def create_session(self, user_id: str) -> Dict:
        """创建新会话"""
        session = {
            "user_id": user_id,
            "state": SessionState.IDLE,
            "conversation_history": [],
            "visual_analysis_results": [],
            "user_profile": {},
            "current_occasion": None,
            "created_at": time.time(),
            "last_active": time.time()
        }
        self.sessions[user_id] = session
        print(f"[会话] 创建新会话: {user_id}")
        return session
    
    def get_session(self, user_id: str) -> Dict:
        """获取会话"""
        if user_id not in self.sessions:
            return self.create_session(user_id)
        
        # 更新最后活跃时间
        self.sessions[user_id]["last_active"] = time.time()
        return self.sessions[user_id]
    
    def update_state(self, user_id: str, new_state: SessionState):
        """更新会话状态"""
        session = self.get_session(user_id)
        old_state = session["state"]
        session["state"] = new_state
        print(f"[会话] 用户{user_id}状态变更: {old_state} -> {new_state}")
    
    def add_message(self, user_id: str, role: str, content: str, metadata: Optional[Dict] = None):
        """添加消息到对话历史"""
        session = self.get_session(user_id)
        message = {
            "role": role,
            "content": content,
            "timestamp": time.time()
        }
        if metadata:
            message["metadata"] = metadata
        
        session["conversation_history"].append(message)
        
        # 限制历史长度（保留最近50条）
        if len(session["conversation_history"]) > 50:
            session["conversation_history"] = session["conversation_history"][-50:]
    
    def add_visual_analysis(self, user_id: str, analysis_result: Dict):
        """添加视觉分析结果"""
        session = self.get_session(user_id)
        session["visual_analysis_results"].append({
            "timestamp": time.time(),
            "result": analysis_result
        })
        
        # 限制历史长度（保留最近10次）
        if len(session["visual_analysis_results"]) > 10:
            session["visual_analysis_results"] = session["visual_analysis_results"][-10:]
    
    def get_recent_visual_analysis(self, user_id: str) -> Optional[Dict]:
        """获取最近的视觉分析结果"""
        session = self.get_session(user_id)
        if session["visual_analysis_results"]:
            return session["visual_analysis_results"][-1]["result"]
        return None
    
    def get_conversation_history(self, user_id: str, last_n: int = 10) -> List[Dict]:
        """获取对话历史"""
        session = self.get_session(user_id)
        history = session["conversation_history"]
        return history[-last_n:] if len(history) > last_n else history
    
    def clear_session(self, user_id: str):
        """清除会话"""
        if user_id in self.sessions:
            del self.sessions[user_id]
            print(f"[会话] 清除会话: {user_id}")
    
    def cleanup_inactive_sessions(self, timeout_seconds: int = 3600):
        """清理不活跃的会话"""
        current_time = time.time()
        inactive_users = []
        
        for user_id, session in self.sessions.items():
            if current_time - session["last_active"] > timeout_seconds:
                inactive_users.append(user_id)
        
        for user_id in inactive_users:
            self.clear_session(user_id)
        
        if inactive_users:
            print(f"[会话] 清理了{len(inactive_users)}个不活跃会话")


# 创建全局会话管理器实例
session_manager = SessionManager()
