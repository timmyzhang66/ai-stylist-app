"""
数据库客户端封装 (MySQL版本)
"""
import mysql.connector
from mysql.connector import Error
from typing import Optional, List, Dict
import json
from contextlib import contextmanager


class DatabaseClient:
    """MySQL数据库客户端"""
    
    def __init__(self, host: str, port: int, user: str, password: str, database: str):
        """
        初始化MySQL连接
        
        Args:
            host: 数据库主机地址
            port: 数据库端口
            user: 数据库用户名
            password: 数据库密码
            database: 数据库名称
        """
        self.config = {
            'host': host,
            'port': port,
            'user': user,
            'password': password,
            'database': database,
            'charset': 'utf8mb4',
            'use_unicode': True,
            'autocommit': True
        }
    
    @contextmanager
    def get_connection(self):
        """获取数据库连接（上下文管理器）"""
        conn = None
        try:
            conn = mysql.connector.connect(**self.config)
            yield conn
        except Error as e:
            print(f"[数据库] 连接错误: {e}")
            raise
        finally:
            if conn and conn.is_connected():
                conn.close()
    
    def _execute_query(self, query: str, params: tuple = None, fetch_one: bool = False, fetch_all: bool = False):
        """执行SQL查询的通用方法"""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor(dictionary=True)
                cursor.execute(query, params or ())
                
                if fetch_one:
                    result = cursor.fetchone()
                    cursor.close()
                    return result
                elif fetch_all:
                    result = cursor.fetchall()
                    cursor.close()
                    return result
                else:
                    # INSERT/UPDATE/DELETE
                    last_id = cursor.lastrowid
                    cursor.close()
                    return last_id
        except Error as e:
            print(f"[数据库] 查询错误: {e}")
            return None
    
    # ==================== 用户相关 ====================
    
    def get_user_profile(self, user_id: str) -> Optional[Dict]:
        """获取用户资料"""
        query = "SELECT * FROM user_profiles WHERE user_id = %s"
        return self._execute_query(query, (user_id,), fetch_one=True)
    
    def upsert_user_profile(self, user_id: str, profile_data: Dict) -> bool:
        """创建或更新用户资料"""
        try:
            # 检查是否存在
            existing = self.get_user_profile(user_id)
            
            if existing:
                # 更新
                set_clause = ", ".join([f"{k} = %s" for k in profile_data.keys()])
                query = f"UPDATE user_profiles SET {set_clause} WHERE user_id = %s"
                params = tuple(profile_data.values()) + (user_id,)
            else:
                # 插入
                profile_data['user_id'] = user_id
                columns = ", ".join(profile_data.keys())
                placeholders = ", ".join(["%s"] * len(profile_data))
                query = f"INSERT INTO user_profiles ({columns}) VALUES ({placeholders})"
                params = tuple(profile_data.values())
            
            self._execute_query(query, params)
            return True
        except Exception as e:
            print(f"[数据库] 更新用户资料失败: {e}")
            return False
    
    # ==================== 衣橱相关 ====================
    
    def get_wardrobe(self, user_id: str) -> List[Dict]:
        """获取用户衣橱"""
        query = "SELECT * FROM wardrobe_items WHERE user_id = %s ORDER BY created_at DESC"
        result = self._execute_query(query, (user_id,), fetch_all=True)
        return result or []
    
    def add_wardrobe_item(self, user_id: str, item_data: Dict) -> Optional[str]:
        """添加衣橱单品"""
        try:
            item_data['user_id'] = user_id
            
            # 处理JSON字段
            if 'tags' in item_data and isinstance(item_data['tags'], list):
                item_data['tags'] = json.dumps(item_data['tags'])
            
            columns = ", ".join(item_data.keys())
            placeholders = ", ".join(["%s"] * len(item_data))
            query = f"INSERT INTO wardrobe_items ({columns}) VALUES ({placeholders})"
            
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute(query, tuple(item_data.values()))
                # 获取插入的ID（MySQL使用UUID，需要单独查询）
                cursor.execute("SELECT LAST_INSERT_ID() as id")
                result = cursor.fetchone()
                cursor.close()
                return str(result[0]) if result else None
        except Exception as e:
            print(f"[数据库] 添加衣橱单品失败: {e}")
            return None
    
    def update_wardrobe_item(self, item_id: str, updates: Dict) -> bool:
        """更新衣橱单品"""
        try:
            # 处理JSON字段
            if 'tags' in updates and isinstance(updates['tags'], list):
                updates['tags'] = json.dumps(updates['tags'])
            
            set_clause = ", ".join([f"{k} = %s" for k in updates.keys()])
            query = f"UPDATE wardrobe_items SET {set_clause} WHERE id = %s"
            params = tuple(updates.values()) + (item_id,)
            
            self._execute_query(query, params)
            return True
        except Exception as e:
            print(f"[数据库] 更新衣橱单品失败: {e}")
            return False
    
    def delete_wardrobe_item(self, item_id: str) -> bool:
        """删除衣橱单品"""
        try:
            query = "DELETE FROM wardrobe_items WHERE id = %s"
            self._execute_query(query, (item_id,))
            return True
        except Exception as e:
            print(f"[数据库] 删除衣橱单品失败: {e}")
            return False
    
    # ==================== 咨询会话相关 ====================
    
    def create_session(self, user_id: str, session_data: Dict) -> Optional[str]:
        """创建咨询会话"""
        try:
            session_data['user_id'] = user_id
            
            # 处理JSON字段
            for key in ['weather_data', 'conversation_history', 'visual_analyses', 'recommendations']:
                if key in session_data and isinstance(session_data[key], (dict, list)):
                    session_data[key] = json.dumps(session_data[key])
            
            columns = ", ".join(session_data.keys())
            placeholders = ", ".join(["%s"] * len(session_data))
            query = f"INSERT INTO consultation_sessions ({columns}) VALUES ({placeholders})"
            
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute(query, tuple(session_data.values()))
                cursor.execute("SELECT LAST_INSERT_ID() as id")
                result = cursor.fetchone()
                cursor.close()
                return str(result[0]) if result else None
        except Exception as e:
            print(f"[数据库] 创建会话失败: {e}")
            return None
    
    def update_session(self, session_id: str, updates: Dict) -> bool:
        """更新咨询会话"""
        try:
            # 处理JSON字段
            for key in ['weather_data', 'conversation_history', 'visual_analyses', 'recommendations']:
                if key in updates and isinstance(updates[key], (dict, list)):
                    updates[key] = json.dumps(updates[key])
            
            set_clause = ", ".join([f"{k} = %s" for k in updates.keys()])
            query = f"UPDATE consultation_sessions SET {set_clause} WHERE id = %s"
            params = tuple(updates.values()) + (session_id,)
            
            self._execute_query(query, params)
            return True
        except Exception as e:
            print(f"[数据库] 更新会话失败: {e}")
            return False
    
    def get_user_sessions(self, user_id: str, limit: int = 10) -> List[Dict]:
        """获取用户的咨询历史"""
        query = "SELECT * FROM consultation_sessions WHERE user_id = %s ORDER BY created_at DESC LIMIT %s"
        result = self._execute_query(query, (user_id, limit), fetch_all=True)
        return result or []
    
    # ==================== 穿搭方案相关 ====================
    
    def save_outfit_plan(self, user_id: str, plan_data: Dict) -> Optional[str]:
        """保存穿搭方案"""
        try:
            plan_data['user_id'] = user_id
            
            # 处理JSON字段
            for key in ['items', 'accessories']:
                if key in plan_data and isinstance(plan_data[key], (dict, list)):
                    plan_data[key] = json.dumps(plan_data[key])
            
            columns = ", ".join(plan_data.keys())
            placeholders = ", ".join(["%s"] * len(plan_data))
            query = f"INSERT INTO outfit_plans ({columns}) VALUES ({placeholders})"
            
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute(query, tuple(plan_data.values()))
                cursor.execute("SELECT LAST_INSERT_ID() as id")
                result = cursor.fetchone()
                cursor.close()
                return str(result[0]) if result else None
        except Exception as e:
            print(f"[数据库] 保存穿搭方案失败: {e}")
            return None
    
    def get_outfit_plans(self, user_id: str, limit: int = 20) -> List[Dict]:
        """获取用户的穿搭方案"""
        query = "SELECT * FROM outfit_plans WHERE user_id = %s ORDER BY created_at DESC LIMIT %s"
        result = self._execute_query(query, (user_id, limit), fetch_all=True)
        return result or []
    
    def toggle_favorite_outfit(self, plan_id: str, is_favorite: bool) -> bool:
        """切换穿搭方案收藏状态"""
        try:
            query = "UPDATE outfit_plans SET is_favorite = %s WHERE id = %s"
            self._execute_query(query, (is_favorite, plan_id))
            return True
        except Exception as e:
            print(f"[数据库] 切换收藏状态失败: {e}")
            return False
    
    # ==================== 知识库相关 ====================
    
    def get_knowledge_by_category(self, category: str, limit: int = 10) -> List[Dict]:
        """根据分类获取知识"""
        query = "SELECT * FROM fashion_knowledge WHERE category = %s LIMIT %s"
        result = self._execute_query(query, (category, limit), fetch_all=True)
        return result or []
    
    def search_knowledge(self, query_text: str, limit: int = 5) -> List[Dict]:
        """搜索知识（简单文本搜索）"""
        query = "SELECT * FROM fashion_knowledge WHERE content LIKE %s LIMIT %s"
        result = self._execute_query(query, (f"%{query_text}%", limit), fetch_all=True)
        return result or []
