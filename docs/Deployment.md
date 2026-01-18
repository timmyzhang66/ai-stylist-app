# AI穿搭助手 - 部署指南

本指南将引导您完成AI穿搭助手应用的完整部署流程，包括后端服务、数据库和前端应用。

## 1. 先决条件

在开始之前，请确保您已准备好以下账户和工具：

- **Google AI Studio API密钥**: 用于访问Gemini模型。
- **Supabase账户**: 用于PostgreSQL数据库和存储。
- **Railway账户** (可选): 用于轻松部署后端服务。
- **Node.js和npm**: 用于运行前端应用。
- **Python 3.11+和pip**: 用于运行后端服务。
- **Git**: 用于版本控制。

## 2. 后端部署

### 2.1 本地运行

1.  **克隆项目**

    ```bash
    git clone <your-repo-url>
    cd ai-stylist-app/backend
    ```

2.  **安装依赖**

    ```bash
    pip install -r requirements.txt
    ```

3.  **配置环境变量**

    复制环境变量示例文件并填入您的API密钥和数据库信息。

    ```bash
    cp .env.example .env
    ```

    编辑`.env`文件：

    ```env
    GOOGLE_API_KEY=your-google-api-key-here
    SUPABASE_URL=https://your-project-id.supabase.co
    SUPABASE_KEY=your-supabase-anon-key
    # ... 其他密钥
    ```

4.  **设置数据库**

    - 登录您的Supabase账户，创建一个新项目。
    - 进入项目的`SQL Editor`。
    - 复制`backend/database/schema.sql`文件中的所有内容，粘贴到SQL编辑器中并执行。
    - 这将创建所有需要的表和索引。

5.  **运行服务**

    ```bash
    python main.py
    ```

    服务将在`http://localhost:8000`上运行。

### 2.2 使用Railway部署 (推荐)

Railway可以极大地简化后端部署流程。

1.  **登录Railway**

    ```bash
    railway login
    ```

2.  **创建项目**

    ```bash
    railway init
    ```

3.  **关联项目**

    将您的本地项目与Railway上的新项目关联。

4.  **设置环境变量**

    在Railway项目的`Variables`选项卡中，添加`.env`文件中的所有环境变量。

5.  **部署**

    ```bash
    railway up
    ```

    Railway会自动检测`requirements.txt`并使用`uvicorn`启动服务。您的API将获得一个公共URL。

## 3. 前端部署

### 3.1 本地运行

1.  **安装依赖**

    ```bash
    cd ../frontend
    npm install
    ```

2.  **配置API地址**

    如果您的后端部署在云端，请修改`frontend/src/services/websocket.ts`中的`API_URL`为您后端的公共URL。

    ```typescript
    const API_URL = 'https://your-backend-url.up.railway.app';
    ```

3.  **运行应用**

    ```bash
    npx expo start
    ```

    使用手机上的Expo Go应用扫描二维码，即可在手机上运行APP。

### 3.2 构建并发布 (EAS)

Expo Application Services (EAS) 可以帮助您构建并发布应用到App Store和Google Play。

1.  **安装EAS CLI**

    ```bash
    npm install -g eas-cli
    ```

2.  **登录并配置**

    ```bash
    eas login
    eas build:configure
    ```

3.  **构建应用**

    ```bash
    # 构建Android应用
    eas build --platform android

    # 构建iOS应用
    eas build --platform ios
    ```

4.  **提交到应用商店**

    构建完成后，EAS会提供下载链接。您可以使用EAS Submit或手动将构建好的文件提交到Google Play Console和App Store Connect。

    ```bash
    eas submit --platform android
    eas submit --platform ios
    ```

## 4. 知识库填充 (可选)

为了让AI的建议更专业，您可以填充`fashion_knowledge`表。

1.  **登录Supabase后台**。
2.  **进入Table Editor**，选择`fashion_knowledge`表。
3.  **手动添加**或**通过CSV导入**更多关于色彩、版型、风格、场合的专业知识。

## 5. 总结

完成以上步骤后，您的AI穿搭助手应用就成功部署并可以运行了。祝贺您！
