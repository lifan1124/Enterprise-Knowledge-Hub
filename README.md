# 企业知识中心

企业内部文档管理与知识问答系统。包含角色权限、文档上传和维护、版本历史、附件下载替换、审计日志及用户管理。

## 本地开发

后端使用项目上级目录的虚拟环境：

```powershell
cd backend
..\..\.venv\Scripts\python.exe -m alembic upgrade head
..\..\.venv\Scripts\python.exe -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

前端：

```powershell
cd frontend
npm install
npm run dev
```

访问 `http://localhost:5173`。

## 大模型知识问答配置

问答功能会先从当前用户有权访问的企业文档中检索相关内容，再将命中文档作为上下文交给大模型。若没有匹配文档，模型会明确说明后使用通用知识回答。

在 `backend/.env` 中填写 OpenAI 兼容接口的配置：

```env
LLM_ENABLED=true
LLM_API_KEY=your-provider-api-key
LLM_BASE_URL=https://api.openai.com/v1
LLM_MODEL=gpt-4o-mini
LLM_TIMEOUT_SECONDS=45
LLM_KNOWLEDGE_TOP_K=5
LLM_DOCUMENT_MAX_CHARS=4000
```

也可以使用提供 OpenAI 兼容接口的其他供应商，但要替换为该供应商提供的 `LLM_BASE_URL`、模型名称和 API Key。API Key 只能放在后端 `.env`，不要放入前端代码或前端环境变量。修改后重启后端服务。

## Docker 部署

```powershell
Copy-Item .env.example .env
# 在 .env 中设置安全的 SECRET_KEY
docker compose up --build -d
```

访问 `http://localhost:8080`。Compose 使用持久化卷保存 SQLite 数据库与上传文件。

## 验证

```powershell
cd backend
..\..\.venv\Scripts\python.exe -m pytest -q

cd ..\frontend
npm run test
npm run build
```
