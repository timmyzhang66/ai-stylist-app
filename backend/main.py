"""
AI穿搭助手后端服务
"""
import asyncio
from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from typing import Optional
import json

from config import settings
from agents.stylist_agent import StylistAgent

# 创建FastAPI应用
app = FastAPI(
    title="AI穿搭助手API",
    description="基于语音触发和视频分析的AI穿搭助手后端服务",
    version="1.0.0"
)

# 添加CORS支持
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 生产环境应该设置具体的域名
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 创建全局Agent实例
stylist_agent = StylistAgent(
    api_key=settings.google_api_key,
    use_gemini_intent=False  # 初期使用规则引擎，后期可改为True
)

# 存储活跃的WebSocket连接
active_connections: dict[str, WebSocket] = {}


# ==================== 数据模型 ====================

class MessageRequest(BaseModel):
    """消息请求模型"""
    user_id: str
    message: str
    video_frame: Optional[str] = None


class AnalyzeImageRequest(BaseModel):
    """图像分析请求模型"""
    image_data: str
    context: Optional[str] = ""


# ==================== HTTP端点 ====================

@app.get("/")
async def root():
    """根端点"""
    return {
        "service": "AI穿搭助手API",
        "version": "1.0.0",
        "status": "running"
    }


@app.get("/health")
async def health_check():
    """健康检查"""
    return {
        "status": "healthy",
        "active_connections": len(active_connections)
    }


@app.post("/api/analyze-image")
async def analyze_image(request: AnalyzeImageRequest):
    """
    分析单张图片（HTTP接口）
    用于测试或非实时场景
    """
    try:
        result = stylist_agent.visual_agent.analyze(
            request.image_data,
            request.context
        )
        return JSONResponse(content=result)
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/message")
async def process_message(request: MessageRequest):
    """
    处理消息（HTTP接口）
    用于测试或非实时场景
    """
    try:
        response = await stylist_agent.process_message(
            user_id=request.user_id,
            message=request.message,
            video_frame=request.video_frame
        )
        return JSONResponse(content=response)
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ==================== WebSocket端点 ====================

@app.websocket("/ws/{user_id}")
async def websocket_endpoint(websocket: WebSocket, user_id: str):
    """
    WebSocket连接端点
    用于实时交互
    """
    await websocket.accept()
    active_connections[user_id] = websocket
    print(f"[WebSocket] 用户{user_id}已连接，当前活跃连接数: {len(active_connections)}")
    
    try:
        # 发送欢迎消息
        await websocket.send_json({
            "type": "system",
            "text": "你好！我是你的AI穿搭助手小搭，很高兴为你服务。请告诉我你今天的穿搭需求吧～",
            "timestamp": asyncio.get_event_loop().time()
        })
        
        while True:
            # 接收消息
            data = await websocket.receive_json()
            
            message_type = data.get("type")  # "voice", "text"
            content = data.get("content")
            video_frame = data.get("video_frame")  # base64
            
            print(f"[WebSocket] 收到消息 - 用户: {user_id}, 类型: {message_type}")
            
            # 处理消息
            response = await stylist_agent.process_message(
                user_id=user_id,
                message=content,
                video_frame=video_frame
            )
            
            # 发送回复
            await websocket.send_json({
                "type": "assistant",
                **response,
                "timestamp": asyncio.get_event_loop().time()
            })
            
    except WebSocketDisconnect:
        print(f"[WebSocket] 用户{user_id}断开连接")
        if user_id in active_connections:
            del active_connections[user_id]
    
    except Exception as e:
        print(f"[WebSocket] 错误: {e}")
        if user_id in active_connections:
            del active_connections[user_id]
        try:
            await websocket.close()
        except:
            pass


# ==================== 启动事件 ====================

@app.on_event("startup")
async def startup_event():
    """应用启动时执行"""
    print("=" * 50)
    print("AI穿搭助手后端服务启动中...")
    print(f"环境: {settings.environment}")
    print(f"端口: {settings.port}")
    print("=" * 50)


@app.on_event("shutdown")
async def shutdown_event():
    """应用关闭时执行"""
    print("AI穿搭助手后端服务关闭中...")
    # 清理资源
    for user_id, ws in active_connections.items():
        try:
            await ws.close()
        except:
            pass
    active_connections.clear()


# ==================== 主函数 ====================

if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=settings.port,
        reload=settings.environment == "development",
        log_level=settings.log_level
    )
