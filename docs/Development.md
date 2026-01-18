# AI穿搭助手 - 开发指南

本文档为开发者提供项目的技术细节、架构说明和开发建议。

## 项目架构

### 后端架构

后端采用FastAPI框架，基于事件驱动和Agent协作的设计模式。

```
backend/
├── agents/                    # Agent系统
│   ├── intent_classifier.py  # 意图分类器（判断是否需要视觉分析）
│   ├── visual_agent.py        # 视觉分析Agent（使用Gemini+MediaPipe）
│   ├── session_manager.py     # 会话管理器（状态机）
│   └── stylist_agent.py       # 主协调Agent
├── api/                       # API路由（未来扩展）
├── database/                  # 数据库相关
│   ├── schema.sql             # 数据库表结构
│   └── client.py              # 数据库客户端封装
├── utils/                     # 工具函数（未来扩展）
├── config.py                  # 配置管理
└── main.py                    # 主入口（FastAPI应用）
```

### 前端架构

前端采用React Native + Expo，实现跨平台移动应用。

```
frontend/
├── src/
│   ├── screens/               # 页面组件
│   │   ├── HomeScreen.tsx     # 首页
│   │   ├── ConsultationScreen.tsx  # 咨询页面（核心）
│   │   └── WardrobeScreen.tsx # 衣橱页面
│   ├── components/            # 通用组件（未来扩展）
│   ├── services/              # 服务层
│   │   └── websocket.ts       # WebSocket通信
│   └── store/                 # 状态管理（未来扩展）
├── App.tsx                    # 应用入口
├── app.json                   # Expo配置
└── package.json               # 依赖管理
```

## 核心流程

### 1. 语音触发的视频分析流程

这是整个系统最核心的创新点，通过智能判断减少99%的API成本。

**流程图：**

```
用户说话
    ↓
语音识别（前端）
    ↓
发送文本到后端（WebSocket）
    ↓
意图分类器判断是否需要视觉分析
    ↓
    ├─ 需要视觉 → 捕获视频帧 → Gemini分析 → 生成回复
    └─ 不需要视觉 → 直接生成回复（基于对话历史）
```

**关键代码：**

- 前端：`ConsultationScreen.tsx`中的`sendMessage`函数
- 后端：`stylist_agent.py`中的`process_message`方法

### 2. Agent协作机制

系统采用多Agent协作模式，每个Agent负责特定任务：

- **意图分类Agent**: 判断用户意图，决定是否需要视觉分析
- **视觉分析Agent**: 使用Gemini+MediaPipe分析图像
- **主协调Agent**: 整合所有信息，生成最终回复

**扩展建议：**

未来可以添加更多专业Agent，例如：
- 色彩分析Agent（基于色彩理论）
- 风格推荐Agent（基于用户历史偏好）
- 购物建议Agent（集成电商API）

## 开发建议

### 后端开发

1.  **添加新的Agent**

    在`backend/agents/`目录下创建新的Agent类，继承基础结构：

    ```python
    class NewAgent:
        def __init__(self, api_key: str):
            genai.configure(api_key=api_key)
            self.model = genai.GenerativeModel('gemini-2.0-flash-exp')
        
        def analyze(self, input_data: Dict) -> Dict:
            # 实现您的分析逻辑
            pass
    ```

2.  **添加新的API端点**

    在`main.py`中添加新的路由：

    ```python
    @app.post("/api/your-endpoint")
    async def your_endpoint(request: YourRequest):
        # 实现您的逻辑
        pass
    ```

3.  **数据库操作**

    使用`database/client.py`中的`DatabaseClient`类进行数据库操作，避免直接使用Supabase客户端。

### 前端开发

1.  **添加新页面**

    在`src/screens/`目录下创建新的页面组件，并在`App.tsx`中注册路由。

2.  **状态管理**

    目前使用React的`useState`进行本地状态管理。如果状态变得复杂，建议引入Zustand或Redux。

3.  **样式规范**

    使用React Native Paper的主题系统保持UI一致性。

## 测试

### 后端测试

创建`backend/tests/`目录，使用pytest进行单元测试：

```python
# tests/test_intent_classifier.py
from agents.intent_classifier import IntentClassifier

def test_visual_intent():
    classifier = IntentClassifier()
    result = classifier.classify("你看这件衣服怎么样")
    assert result["needs_visual"] == True

def test_text_intent():
    classifier = IntentClassifier()
    result = classifier.classify("我要参加婚礼")
    assert result["needs_visual"] == False
```

运行测试：

```bash
pytest tests/
```

### 前端测试

使用Jest和React Native Testing Library进行组件测试。

## 性能优化

1.  **成本优化**
    - 使用规则引擎进行意图分类（零成本）
    - 设置合理的防抖间隔（避免频繁分析）
    - 缓存分析结果（Redis）

2.  **响应速度优化**
    - 使用WebSocket保持长连接
    - 异步处理耗时操作
    - 前端显示"思考中"状态

3.  **用户体验优化**
    - 提供清晰的状态反馈
    - 优雅的错误处理
    - 离线功能支持（未来）

## 安全性

1.  **API密钥保护**
    - 绝不在前端代码中硬编码API密钥
    - 使用环境变量管理敏感信息

2.  **数据隐私**
    - 不存储原始视频流
    - 对敏感数据进行加密
    - 遵守GDPR和相关隐私法规

3.  **访问控制**
    - 实现用户认证（Supabase Auth）
    - 使用Row Level Security (RLS)保护数据

## 未来扩展方向

1.  **功能扩展**
    - 虚拟试衣功能
    - 社交分享功能
    - 穿搭日历
    - 购物链接集成

2.  **技术升级**
    - 引入向量数据库（Pinecone）实现RAG
    - 使用Redis缓存提升性能
    - 添加用户行为分析

3.  **商业化**
    - 会员订阅系统
    - 品牌合作推广
    - 个人造型师服务

## 常见问题

**Q: 如何切换到GPT模型？**

A: 修改`agents/`目录下各Agent的初始化代码，将`gemini-2.0-flash-exp`替换为OpenAI的模型名称，并使用OpenAI SDK。

**Q: 如何添加更多语言支持？**

A: 修改Prompt中的语言，并在前端添加语言选择功能。Gemini支持多种语言。

**Q: 如何处理高并发？**

A: 使用Redis进行会话管理，使用消息队列（Celery）处理耗时任务，并考虑使用Kubernetes进行水平扩展。

## 贡献指南

欢迎提交Pull Request！请确保：

1.  代码符合PEP 8（Python）和ESLint（TypeScript）规范
2.  添加必要的注释和文档
3.  通过所有测试
4.  更新相关文档

---

**作者**: Manus AI  
**更新日期**: 2026年1月
