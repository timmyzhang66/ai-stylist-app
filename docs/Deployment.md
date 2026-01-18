# AI穿搭助手 - 部署指南

本指南将引导您完成AI穿搭助手应用的完整部署流程，包括后端服务、MySQL数据库和前端应用。

## 1. 先决条件

在开始之前，请确保您已准备好以下账户和工具：

- **Google AI Studio API密钥**: 用于访问Gemini模型
- **MySQL数据库**: 本地MySQL 8.0+或云端MySQL服务（如PlanetScale、AWS RDS）
- **Railway账户** (可选): 用于轻松部署后端服务
- **Node.js和npm**: 用于运行前端应用
- **Python 3.11+和pip**: 用于运行后端服务
- **Git**: 用于版本控制

## 2. 数据库部署

### 2.1 本地MySQL

如果您在本地开发，可以使用Docker快速启动MySQL：

```bash
docker run --name ai-stylist-mysql \
  -e MYSQL_ROOT_PASSWORD=your_password \
  -e MYSQL_DATABASE=ai_stylist \
  -p 3306:3306 \
  -d mysql:8.0
```

然后导入表结构：

```bash
mysql -h localhost -u root -p ai_stylist < backend/database/schema.sql
```

### 2.2 云端MySQL (推荐生产环境)

#### 选项A: PlanetScale (推荐)

PlanetScale提供免费的MySQL数据库，非常适合小型应用。

1. 访问 https://planetscale.com/ 注册账户
2. 创建新数据库
3. 获取连接字符串
4. 在PlanetScale控制台中执行`backend/database/schema.sql`的内容

#### 选项B: AWS RDS

1. 在AWS控制台创建RDS MySQL实例
2. 配置安全组允许外部访问
3. 使用MySQL客户端连接并导入表结构

#### 选项C: Railway MySQL

Railway也提供托管的MySQL服务：

```bash
railway add mysql
```

## 3. 后端部署

### 3.1 本地运行

1. **克隆项目**

   ```bash
   git clone https://github.com/timmyzhang66/ai-stylist-app.git
   cd ai-stylist-app/backend
   ```

2. **安装依赖**

   ```bash
   pip install -r requirements.txt
   ```

3. **配置环境变量**

   复制环境变量示例文件并填入您的配置。

   ```bash
   cp .env.example .env
   ```

   编辑`.env`文件：

   ```env
   GOOGLE_API_KEY=your-google-api-key-here
   
   # MySQL配置
   MYSQL_HOST=localhost
   MYSQL_PORT=3306
   MYSQL_USER=root
   MYSQL_PASSWORD=your_password
   MYSQL_DATABASE=ai_stylist
   
   # 其他可选配置...
   ```

4. **运行服务**

   ```bash
   python main.py
   ```

   服务将在`http://localhost:8000`上运行。

### 3.2 使用Railway部署 (推荐)

Railway可以极大地简化后端部署流程。

1. **登录Railway**

   ```bash
   railway login
   ```

2. **初始化项目**

   ```bash
   cd backend
   railway init
   ```

3. **添加MySQL服务**

   在Railway控制台中添加MySQL插件，或使用命令：

   ```bash
   railway add mysql
   ```

4. **设置环境变量**

   在Railway项目的`Variables`选项卡中，添加以下环境变量：

   - `GOOGLE_API_KEY`: 您的Google AI API密钥
   - `MYSQL_HOST`: Railway会自动设置（如果使用Railway MySQL）
   - `MYSQL_PORT`: 通常是3306
   - `MYSQL_USER`: Railway会自动设置
   - `MYSQL_PASSWORD`: Railway会自动设置
   - `MYSQL_DATABASE`: Railway会自动设置

5. **部署**

   ```bash
   railway up
   ```

   Railway会自动检测`requirements.txt`并使用`uvicorn`启动服务。您的API将获得一个公共URL。

6. **初始化数据库表**

   连接到Railway的MySQL并执行`backend/database/schema.sql`中的SQL语句。

### 3.3 使用Docker部署

创建`Dockerfile`：

```dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

CMD ["python", "main.py"]
```

构建并运行：

```bash
docker build -t ai-stylist-backend .
docker run -p 8000:8000 --env-file .env ai-stylist-backend
```

## 4. 前端部署

### 4.1 本地运行

1. **安装依赖**

   ```bash
   cd ../frontend
   npm install
   ```

2. **配置API地址**

   如果您的后端部署在云端，请修改`frontend/src/services/websocket.ts`中的`API_URL`为您后端的公共URL。

   ```typescript
   const API_URL = 'https://your-backend-url.up.railway.app';
   ```

3. **运行应用**

   ```bash
   npx expo start
   ```

   使用手机上的Expo Go应用扫描二维码，即可在手机上运行APP。

### 4.2 构建并发布 (EAS)

Expo Application Services (EAS) 可以帮助您构建并发布应用到App Store和Google Play。

1. **安装EAS CLI**

   ```bash
   npm install -g eas-cli
   ```

2. **登录并配置**

   ```bash
   eas login
   eas build:configure
   ```

3. **构建应用**

   ```bash
   # 构建Android应用
   eas build --platform android

   # 构建iOS应用
   eas build --platform ios
   ```

4. **提交到应用商店**

   构建完成后，EAS会提供下载链接。您可以使用EAS Submit或手动将构建好的文件提交到Google Play Console和App Store Connect。

   ```bash
   eas submit --platform android
   eas submit --platform ios
   ```

## 5. 数据库维护

### 5.1 备份

定期备份MySQL数据库：

```bash
mysqldump -h your-host -u your-user -p ai_stylist > backup.sql
```

### 5.2 知识库填充

为了让AI的建议更专业，您可以填充`fashion_knowledge`表：

```sql
INSERT INTO fashion_knowledge (id, category, title, content, tags) VALUES
(UUID(), '色彩', '春季色彩搭配', '春季适合清新明亮的色彩...', JSON_ARRAY('色彩', '季节'));
```

## 6. 监控和日志

### 6.1 应用监控

推荐使用以下工具：

- **Sentry**: 错误追踪和性能监控
- **PostHog**: 用户行为分析
- **Railway Logs**: 查看应用日志

### 6.2 数据库监控

- 监控连接数
- 监控慢查询
- 设置备份策略

## 7. 成本估算

基于1000活跃用户/月的预估：

| 项目 | 服务 | 成本 |
|------|------|------|
| 后端托管 | Railway Hobby | $5-20/月 |
| 数据库 | PlanetScale Free/Scaler | $0-29/月 |
| AI API | Google Gemini | $50-100/月 |
| 前端托管 | Expo (免费) | $0 |
| **总计** | | **$55-150/月** |

## 8. 安全建议

1. **环境变量**: 绝不在代码中硬编码敏感信息
2. **数据库访问**: 使用强密码，限制访问IP
3. **API密钥**: 定期轮换API密钥
4. **HTTPS**: 确保所有通信使用HTTPS
5. **备份**: 定期备份数据库

## 9. 故障排查

### 后端无法启动

- 检查环境变量是否正确配置
- 检查MySQL连接是否正常
- 查看日志文件

### 数据库连接失败

- 确认MySQL服务正在运行
- 检查防火墙设置
- 验证连接信息

### API调用失败

- 检查Google API密钥是否有效
- 确认网络可以访问Google服务
- 查看API配额使用情况

## 10. 总结

完成以上步骤后，您的AI穿搭助手应用就成功部署并可以运行了。建议从Railway + PlanetScale的组合开始，这是最简单且成本最低的方案。

祝贺您！🎉
