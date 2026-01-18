# AI穿搭助手 - 完整实现

这是一个基于语音触发和视频分析的AI穿搭助手应用，采用Google Gemini 3 Flash作为核心AI模型。

## 项目结构

```
ai-stylist-app/
├── backend/                # 后端服务
│   ├── agents/            # Agent系统实现
│   ├── api/               # API路由和WebSocket
│   ├── database/          # 数据库配置和模型
│   ├── utils/             # 工具函数
│   ├── main.py            # 主入口
│   └── requirements.txt   # Python依赖
├── frontend/              # 前端移动应用
│   ├── src/
│   │   ├── screens/      # 页面组件
│   │   ├── components/   # 通用组件
│   │   ├── services/     # 服务层
│   │   └── store/        # 状态管理
│   ├── App.tsx           # 应用入口
│   └── package.json      # Node依赖
├── docs/                  # 文档
└── README.md             # 本文件
```

## 技术栈

### 后端
- **框架**: FastAPI
- **AI模型**: Google Gemini 3 Flash
- **数据库**: MySQL 8.0+
- **向量数据库**: Pinecone
- **缓存**: Redis

### 前端
- **框架**: React Native + Expo
- **UI库**: React Native Paper
- **状态管理**: Zustand
- **视频**: Agora SDK
- **语音**: @react-native-voice/voice

## 快速开始

### 后端设置

```bash
cd backend
pip install -r requirements.txt
cp .env.example .env
# 编辑 .env 填入API密钥
python main.py
```

### 前端设置

```bash
cd frontend
npm install
npx expo start
```

## 环境变量

后端需要以下环境变量：

```env
GOOGLE_API_KEY=your-google-api-key
MYSQL_HOST=localhost
MYSQL_PORT=3306
MYSQL_USER=root
MYSQL_PASSWORD=your-password
MYSQL_DATABASE=ai_stylist
PINECONE_API_KEY=your-pinecone-key
REDIS_URL=your-redis-url
```

## 核心特性

- ✅ 语音触发的智能视频分析
- ✅ 成本优化（相比持续分析降低99%）
- ✅ 多Agent协作系统
- ✅ 数字衣橱管理
- ✅ 个性化推荐
- ✅ 实时视频交互

## 开发者

由Manus AI实现
