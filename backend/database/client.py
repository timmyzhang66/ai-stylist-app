"""
数据库客户端封装
"""
from supabase import create_client, Client
from typing import Optional, List, Dict
import json


class DatabaseClient:
    """Supabase数据库客户端"""
    
    def __init__(self, url: str, key: str):
        self.client: Client = create_client(url, key)
    
    # ==================== 用户相关 ====================
    
    def get_user_profile(self, user_id: str) -> Optional[Dict]:
        """获取用户资料"""
        try:
            response = self.client.table("user_profiles") \
                .select("*") \
                .eq("user_id", user_id) \
                .single() \
                .execute()
            return response.data
        except Exception as e:
            print(f"[数据库] 获取用户资料失败: {e}")
            return None
    
    def upsert_user_profile(self, user_id: str, profile_data: Dict) -> bool:
        """创建或更新用户资料"""
        try:
            profile_data["user_id"] = user_id
            self.client.table("user_profiles") \
                .upsert(profile_data) \
                .execute()
            return True
        except Exception as e:
            print(f"[数据库] 更新用户资料失败: {e}")
            return False
    
    # ==================== 衣橱相关 ====================
    
    def get_wardrobe(self, user_id: str) -> List[Dict]:
        """获取用户衣橱"""
        try:
            response = self.client.table("wardrobe_items") \
                .select("*") \
                .eq("user_id", user_id) \
                .order("created_at", desc=True) \
                .execute()
            return response.data
        except Exception as e:
            print(f"[数据库] 获取衣橱失败: {e}")
            return []
    
    def add_wardrobe_item(self, user_id: str, item_data: Dict) -> Optional[str]:
        """添加衣橱单品"""
        try:
            item_data["user_id"] = user_id
            response = self.client.table("wardrobe_items") \
                .insert(item_data) \
                .execute()
            return response.data[0]["id"] if response.data else None
        except Exception as e:
            print(f"[数据库] 添加衣橱单品失败: {e}")
            return None
    
    def update_wardrobe_item(self, item_id: str, updates: Dict) -> bool:
        """更新衣橱单品"""
        try:
            self.client.table("wardrobe_items") \
                .update(updates) \
                .eq("id", item_id) \
                .execute()
            return True
        except Exception as e:
            print(f"[数据库] 更新衣橱单品失败: {e}")
            return False
    
    def delete_wardrobe_item(self, item_id: str) -> bool:
        """删除衣橱单品"""
        try:
            self.client.table("wardrobe_items") \
                .delete() \
                .eq("id", item_id) \
                .execute()
            return True
        except Exception as e:
            print(f"[数据库] 删除衣橱单品失败: {e}")
            return False
    
    # ==================== 咨询会话相关 ====================
    
    def create_session(self, user_id: str, session_data: Dict) -> Optional[str]:
        """创建咨询会话"""
        try:
            session_data["user_id"] = user_id
            response = self.client.table("consultation_sessions") \
                .insert(session_data) \
                .execute()
            return response.data[0]["id"] if response.data else None
        except Exception as e:
            print(f"[数据库] 创建会话失败: {e}")
            return None
    
    def update_session(self, session_id: str, updates: Dict) -> bool:
        """更新咨询会话"""
        try:
            self.client.table("consultation_sessions") \
                .update(updates) \
                .eq("id", session_id) \
                .execute()
            return True
        except Exception as e:
            print(f"[数据库] 更新会话失败: {e}")
            return False
    
    def get_user_sessions(self, user_id: str, limit: int = 10) -> List[Dict]:
        """获取用户的咨询历史"""
        try:
            response = self.client.table("consultation_sessions") \
                .select("*") \
                .eq("user_id", user_id) \
                .order("created_at", desc=True) \
                .limit(limit) \
                .execute()
            return response.data
        except Exception as e:
            print(f"[数据库] 获取会话历史失败: {e}")
            return []
    
    # ==================== 穿搭方案相关 ====================
    
    def save_outfit_plan(self, user_id: str, plan_data: Dict) -> Optional[str]:
        """保存穿搭方案"""
        try:
            plan_data["user_id"] = user_id
            response = self.client.table("outfit_plans") \
                .insert(plan_data) \
                .execute()
            return response.data[0]["id"] if response.data else None
        except Exception as e:
            print(f"[数据库] 保存穿搭方案失败: {e}")
            return None
    
    def get_outfit_plans(self, user_id: str, limit: int = 20) -> List[Dict]:
        """获取用户的穿搭方案"""
        try:
            response = self.client.table("outfit_plans") \
                .select("*") \
                .eq("user_id", user_id) \
                .order("created_at", desc=True) \
                .limit(limit) \
                .execute()
            return response.data
        except Exception as e:
            print(f"[数据库] 获取穿搭方案失败: {e}")
            return []
    
    def toggle_favorite_outfit(self, plan_id: str, is_favorite: bool) -> bool:
        """切换穿搭方案收藏状态"""
        try:
            self.client.table("outfit_plans") \
                .update({"is_favorite": is_favorite}) \
                .eq("id", plan_id) \
                .execute()
            return True
        except Exception as e:
            print(f"[数据库] 切换收藏状态失败: {e}")
            return False
    
    # ==================== 知识库相关 ====================
    
    def get_knowledge_by_category(self, category: str, limit: int = 10) -> List[Dict]:
        """根据分类获取知识"""
        try:
            response = self.client.table("fashion_knowledge") \
                .select("*") \
                .eq("category", category) \
                .limit(limit) \
                .execute()
            return response.data
        except Exception as e:
            print(f"[数据库] 获取知识失败: {e}")
            return []
    
    def search_knowledge(self, query: str, limit: int = 5) -> List[Dict]:
        """搜索知识（简单文本搜索）"""
        try:
            response = self.client.table("fashion_knowledge") \
                .select("*") \
                .ilike("content", f"%{query}%") \
                .limit(limit) \
                .execute()
            return response.data
        except Exception as e:
            print(f"[数据库] 搜索知识失败: {e}")
            return []
