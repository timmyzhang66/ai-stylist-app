# AI穿搭助手 - 快速开始

这是一个5分钟快速上手指南，让您快速体验AI穿搭助手的核心功能。

## 前提条件

- Python 3.11+
- Node.js 18+
- MySQL 8.0+（或使用Docker快速启动）
- Google AI Studio API密钥（免费获取：https://aistudio.google.com/）

## 步骤1: 准备MySQL数据库

### 方式A: 使用Docker（推荐）

```bash
# 快速启动MySQL容器
docker run --name ai-stylist-mysql \
  -e MYSQL_ROOT_PASSWORD=your_password \
  -e MYSQL_DATABASE=ai_stylist \
  -p 3306:3306 \
  -d mysql:8.0
```

### 方式B: 使用本地MySQL

确保MySQL服务已启动，然后创建数据库：

```sql
CREATE DATABASE ai_stylist CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

## 步骤2: 初始化数据库表

```bash
# 进入项目目录
cd ai-stylist-app

# 导入数据库表结构
mysql -u root -p ai_stylist < backend/database/schema.sql
```

## 步骤3: 启动后端（5分钟）

```bash
# 进入后端目录
cd backend

# 安装依赖
pip install -r requirements.txt

# 创建环境变量文件
cp .env.example .env

# 编辑.env文件，填入必要的配置
# GOOGLE_API_KEY=your-key-here
# MYSQL_HOST=localhost
# MYSQL_PORT=3306
# MYSQL_USER=root
# MYSQL_PASSWORD=your_password
# MYSQL_DATABASE=ai_stylist

# 启动服务
python main.py
```

后端将在 `http://localhost:8000` 运行。

访问 `http://localhost:8000/health` 检查服务是否正常。

## 步骤4: 测试API（可选）

使用curl或Postman测试图像分析API：

```bash
curl -X POST http://localhost:8000/api/analyze-image \
  -H "Content-Type: application/json" \
  -d '{
    "image_data": "data:image/jpeg;base64,/9j/4AAQ...",
    "context": "分析这件衣服"
  }'
```

## 步骤5: 启动前端（5分钟）

打开新终端：

```bash
# 进入前端目录
cd frontend

# 安装依赖
npm install

# 启动Expo开发服务器
npx expo start
```

## 步骤6: 在手机上运行

1. 在手机上安装 **Expo Go** 应用（App Store或Google Play）
2. 使用Expo Go扫描终端中显示的二维码
3. 应用将在您的手机上启动

## 步骤7: 开始体验

1. 点击"开始穿搭咨询"
2. 允许相机和麦克风权限
3. 对着手机说："我今天要参加朋友的婚礼，帮我看看这件衣服怎么样"
4. AI助手"小搭"会回复您

## 常见问题

**Q: 后端启动失败？**

A: 检查以下几点：
- 是否正确填入了`GOOGLE_API_KEY`
- MySQL服务是否正常运行
- 数据库连接信息是否正确
- 是否已执行数据库表结构初始化

**Q: 数据库连接失败？**

A: 确认MySQL服务正在运行，并检查.env文件中的连接信息是否正确。可以使用以下命令测试连接：

```bash
mysql -h localhost -u root -p -e "SELECT 1"
```

**Q: 前端无法连接后端？**

A: 确保后端正在运行，并且前端的`API_URL`配置正确。如果使用真机测试，需要将`localhost`改为电脑的局域网IP。

**Q: 语音识别不工作？**

A: 确保已授予麦克风权限。iOS需要在真机上测试，模拟器不支持语音识别。

**Q: 不想安装MySQL可以运行吗？**

A: 可以使用Docker快速启动MySQL，或者暂时注释掉数据库相关代码，使用内存存储（但重启后数据会丢失）。

## 使用Docker Compose一键启动（推荐）

项目根目录创建`docker-compose.yml`：

```yaml
version: '3.8'
services:
  mysql:
    image: mysql:8.0
    environment:
      MYSQL_ROOT_PASSWORD: password123
      MYSQL_DATABASE: ai_stylist
    ports:
      - "3306:3306"
    volumes:
      - mysql_data:/var/lib/mysql
      - ./backend/database/schema.sql:/docker-entrypoint-initdb.d/schema.sql

volumes:
  mysql_data:
```

然后运行：

```bash
docker-compose up -d
```

## 下一步

- 阅读 [部署指南](./Deployment.md) 了解如何部署到生产环境
- 阅读 [开发指南](./Development.md) 了解如何扩展功能
- 探索数据库表结构，了解数据模型设计

---

**享受您的AI穿搭助手之旅！** 🎉
