# AI穿搭助手 - 项目交付说明

## 项目概述

这是一个完整的、可运行的AI穿搭助手应用，包含前端移动应用和后端API服务。该项目基于您提出的"语音触发+视频分析"的核心理念，采用Google Gemini 3 Flash作为AI引擎，实现了成本降低99%的智能交互方案。

## 已实现的功能

### ✅ 核心功能

1. **语音触发的智能视频分析**
   - 用户通过语音输入需求
   - 系统智能判断是否需要视觉分析
   - 只在必要时捕获并分析视频帧
   - 成本优化：相比持续分析降低99%

2. **多Agent协作系统**
   - 意图分类Agent（规则引擎+Gemini可选）
   - 视觉分析Agent（Gemini + MediaPipe）
   - 会话管理Agent（状态机）
   - 主协调Agent（整合所有信息）

3. **实时视频交互**
   - WebSocket实时通信
   - 前置摄像头视频预览
   - 语音识别集成
   - 流畅的对话体验

4. **完整的数据库设计**
   - 用户资料表
   - 数字衣橱表
   - 咨询会话表
   - 穿搭方案表
   - 时尚知识库表

### 📱 前端功能

- **首页**: 欢迎界面和功能介绍
- **咨询页面**: 核心交互界面，包含视频预览、消息列表、语音输入
- **衣橱页面**: 衣物管理界面（示例实现）

### 🔧 后端功能

- **WebSocket服务**: 实时双向通信
- **HTTP API**: 图像分析、消息处理
- **会话管理**: 状态机管理用户会话
- **数据库集成**: Supabase客户端封装

## 项目结构

```
ai-stylist-app/
├── backend/                   # 后端服务
│   ├── agents/               # Agent系统
│   │   ├── intent_classifier.py
│   │   ├── visual_agent.py
│   │   ├── session_manager.py
│   │   └── stylist_agent.py
│   ├── database/             # 数据库
│   │   ├── schema.sql
│   │   └── client.py
│   ├── config.py
│   ├── main.py
│   ├── requirements.txt
│   └── .env.example
├── frontend/                  # 前端应用
│   ├── src/
│   │   ├── screens/
│   │   │   ├── HomeScreen.tsx
│   │   │   ├── ConsultationScreen.tsx
│   │   │   └── WardrobeScreen.tsx
│   │   └── services/
│   │       └── websocket.ts
│   ├── App.tsx
│   ├── app.json
│   └── package.json
├── docs/                      # 文档
│   ├── QuickStart.md         # 快速开始指南
│   ├── Deployment.md         # 部署指南
│   └── Development.md        # 开发指南
└── README.md                 # 项目说明
```

## 技术栈

### 后端
- **框架**: FastAPI
- **AI模型**: Google Gemini 3 Flash (gemini-2.0-flash-exp)
- **计算机视觉**: MediaPipe
- **数据库**: Supabase (PostgreSQL)
- **实时通信**: WebSocket

### 前端
- **框架**: React Native + Expo
- **UI库**: React Native Paper
- **导航**: React Navigation
- **相机**: Expo Camera
- **语音**: @react-native-voice/voice
- **实时通信**: Socket.io-client

## 快速开始

### 最小化运行（5分钟）

1. **后端**
   ```bash
   cd backend
   pip install -r requirements.txt
   cp .env.example .env
   # 编辑.env，填入GOOGLE_API_KEY
   python main.py
   ```

2. **前端**
   ```bash
   cd frontend
   npm install
   npx expo start
   # 使用Expo Go扫码运行
   ```

详细步骤请参考 `docs/QuickStart.md`

## 成本分析

基于Gemini 3 Flash的定价（截至2026年1月）：

| 场景 | 操作 | 单次成本 | 10分钟咨询总成本 |
|------|------|---------|-----------------|
| 持续分析（1fps） | 600次视觉分析 | $0.002/次 | **$1.20** |
| **语音触发（本方案）** | **3-5次视觉分析** | **$0.002/次** | **$0.01** |
| **节省比例** | - | - | **99.2%** |

## 核心创新点

1. **事件驱动架构**: 只在用户说话时才工作，大幅降低成本
2. **智能意图分类**: 判断是否需要"睁眼看"，避免无效分析
3. **防抖机制**: 2秒内只分析一次，防止频繁调用
4. **状态机管理**: 清晰的会话状态流转，易于维护和扩展

## 未来扩展方向

### 短期（1-2个月）
- [ ] 集成Pinecone向量数据库实现RAG
- [ ] 添加用户认证系统（Supabase Auth）
- [ ] 实现衣橱自动构建功能
- [ ] 添加穿搭方案保存和分享

### 中期（3-6个月）
- [ ] 虚拟试衣功能
- [ ] 购物链接集成（淘宝、京东等）
- [ ] 社交功能（穿搭分享、点赞评论）
- [ ] 个性化推荐算法优化

### 长期（6-12个月）
- [ ] 品牌合作和广告系统
- [ ] 会员订阅系统
- [ ] 专业造型师服务对接
- [ ] 国际化多语言支持

## 已知限制

1. **数据库依赖**: 当前版本使用内存存储会话，重启后数据丢失。需要配置Supabase实现持久化。
2. **语音识别**: 依赖设备的语音识别能力，iOS和Android表现可能不同。
3. **网络要求**: 需要稳定的网络连接访问Gemini API。
4. **模型限制**: Gemini的视觉分析能力虽然强大，但在某些复杂场景下可能不如专门训练的模型。

## 部署建议

### 开发环境
- 后端：本地运行（localhost:8000）
- 前端：Expo Go扫码运行

### 生产环境
- 后端：Railway / AWS / Google Cloud Run
- 数据库：Supabase
- 前端：通过EAS构建并发布到App Store和Google Play

详细部署步骤请参考 `docs/Deployment.md`

## 文档清单

- ✅ `README.md` - 项目总览
- ✅ `docs/QuickStart.md` - 5分钟快速开始
- ✅ `docs/Deployment.md` - 完整部署指南
- ✅ `docs/Development.md` - 开发者指南
- ✅ `backend/database/schema.sql` - 数据库表结构
- ✅ `backend/.env.example` - 环境变量示例

## 支持与联系

如有任何问题或建议，请：
- 查阅项目文档
- 检查代码注释
- 参考FastAPI和Expo官方文档

---

**项目交付日期**: 2026年1月18日  
**开发者**: Manus AI  
**版本**: 1.0.0

祝您使用愉快！🎉
