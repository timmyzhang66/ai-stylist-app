# AI穿搭助手 - 快速开始

这是一个5分钟快速上手指南，让您快速体验AI穿搭助手的核心功能。

## 前提条件

- Python 3.11+
- Node.js 18+
- Google AI Studio API密钥（免费获取：https://aistudio.google.com/）

## 步骤1: 获取代码

```bash
# 克隆或下载项目
cd ai-stylist-app
```

## 步骤2: 启动后端（5分钟）

```bash
# 进入后端目录
cd backend

# 安装依赖
pip install -r requirements.txt

# 创建环境变量文件
cp .env.example .env

# 编辑.env文件，至少填入Google API密钥
# GOOGLE_API_KEY=your-key-here
# 其他字段可以暂时留空（使用内存存储）

# 启动服务
python main.py
```

后端将在 `http://localhost:8000` 运行。

访问 `http://localhost:8000/health` 检查服务是否正常。

## 步骤3: 测试API（可选）

使用curl或Postman测试图像分析API：

```bash
curl -X POST http://localhost:8000/api/analyze-image \
  -H "Content-Type: application/json" \
  -d '{
    "image_data": "data:image/jpeg;base64,/9j/4AAQ...",
    "context": "分析这件衣服"
  }'
```

## 步骤4: 启动前端（5分钟）

打开新终端：

```bash
# 进入前端目录
cd frontend

# 安装依赖
npm install

# 启动Expo开发服务器
npx expo start
```

## 步骤5: 在手机上运行

1. 在手机上安装 **Expo Go** 应用（App Store或Google Play）
2. 使用Expo Go扫描终端中显示的二维码
3. 应用将在您的手机上启动

## 步骤6: 开始体验

1. 点击"开始穿搭咨询"
2. 允许相机和麦克风权限
3. 对着手机说："我今天要参加朋友的婚礼，帮我看看这件衣服怎么样"
4. AI助手"小搭"会回复您

## 常见问题

**Q: 后端启动失败？**

A: 检查是否正确填入了`GOOGLE_API_KEY`，并确保网络可以访问Google服务。

**Q: 前端无法连接后端？**

A: 确保后端正在运行，并且前端的`API_URL`配置正确。如果使用真机测试，需要将`localhost`改为电脑的局域网IP。

**Q: 语音识别不工作？**

A: 确保已授予麦克风权限。iOS需要在真机上测试，模拟器不支持语音识别。

**Q: 没有Supabase可以运行吗？**

A: 可以！当前版本使用内存存储会话数据，不依赖Supabase。但重启后数据会丢失。

## 下一步

- 阅读 [部署指南](./Deployment.md) 了解如何部署到生产环境
- 阅读 [开发指南](./Development.md) 了解如何扩展功能
- 配置Supabase数据库以持久化数据

---

**享受您的AI穿搭助手之旅！** 🎉
