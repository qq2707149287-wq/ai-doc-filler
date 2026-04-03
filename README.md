# AI Doc Filler

> AI 驱动的文档自动填充工具 - 将重复性文档填写工作自动化

AI Doc Filler 是一款利用 AI 技术自动化处理重复性文档填写工作的效率工具。通过智能信息提取和内容生成能力，实现文档内容的自动填充，解放人力，提高工作效率。

## ✨ 功能特性

- **文档上传**：支持 PDF、Word(.docx)、TXT 文件上传
- **文本输入**：直接粘贴文本进行分析
- **AI 分析**：调用 AI 模型自动提取关键信息
- **模板管理**：创建和管理自定义文档模板
- **智能填充**：AI 自动填充模板字段
- **结果预览**：预览并手动编辑填充结果
- **多格式导出**：支持 PDF 和 Word 格式导出

## 🛠 技术栈

| 类别 | 技术 |
|------|------|
| 前端 | React 18 + TypeScript + Vite 5 + TailwindCSS 3 |
| 后端 | Python 3.11 + FastAPI |
| 数据库 | SQLite + SQLAlchemy 2 |
| AI 服务 | OpenRouter API (qwen/qwen3-plus-preview:free) |
| 文档处理 | pdfplumber + python-docx + reportlab |
| 部署 | Docker Compose + Nginx |

## 🚀 快速开始

### 前提条件

- Python 3.11+
- Node.js 18+
- Docker 和 Docker Compose（可选）

### 本地开发

**后端**

```bash
cd backend
pip install -r requirements.txt
python -m uvicorn app.main:app --reload
```

**前端**

```bash
cd frontend
npm install
npm run dev
```

### Docker 部署

```bash
# 构建并启动
docker-compose up -d

# 查看日志
docker-compose logs -f
```

## ⚙️ 环境变量

| 变量名 | 说明 | 必填 | 默认值 |
|--------|------|------|--------|
| OPENROUTER_API_KEY | OpenRouter API 密钥 | ✅ | - |
| OPENROUTER_BASE_URL | OpenRouter API 地址 | ❌ | https://openrouter.ai/api/v1 |
| AI_MODEL | AI 模型名称 | ❌ | qwen/qwen3-plus-preview:free |
| DATABASE_URL | 数据库连接字符串 | ❌ | sqlite:///data/ai_doc_filler.db |
| MAX_UPLOAD_SIZE | 最大上传文件大小(字节) | ❌ | 10485760 (10MB) |
| TEMP_FILE_TTL | 临时文件保留时间(秒) | ❌ | 86400 (24小时) |

> 复制 `.env.example` 为 `.env` 并按需填写。

## 📚 API 文档

- **Swagger UI**：启动后访问 http://localhost:8000/docs
- **API 参考**：[docs/api_reference.md](docs/api_reference.md)

## 📁 项目结构

```
ai-doc-filler/
├── backend/                  # 后端代码
│   ├── app/
│   │   ├── main.py         # FastAPI 入口
│   │   ├── config.py       # 配置
│   │   ├── models/         # ORM 模型
│   │   ├── routers/       # API 路由
│   │   ├── schemas/        # Pydantic 模型
│   │   ├── services/       # 业务逻辑
│   │   └── utils/          # 工具函数
│   ├── tests/              # 测试
│   └── requirements.txt    # Python 依赖
├── frontend/                # 前端代码
│   ├── src/
│   │   ├── api/           # API 调用
│   │   ├── components/      # React 组件
│   │   ├── context/        # 状态管理
│   │   ├── pages/          # 页面
│   │   └── styles/        # 样式
│   └── package.json        # Node 依赖
├── docs/                    # API 文档
│   ├── openapi.json        # OpenAPI 规范 (JSON)
│   ├── openapi.yaml        # OpenAPI 规范 (YAML)
│   └── api_reference.md     # API 参考文档
├── doc_reference/           # 项目设计文档
├── sample_templates/        # 示例模板
├── Dockerfile.backend       # 后端 Docker 配置
├── Dockerfile.frontend      # 前端 Docker 配置
├── docker-compose.yml      # Docker Compose 配置
└── nginx.conf             # Nginx 配置
```

## 🔧 API 接口

### 文档处理

- `POST /api/v1/documents/upload` - 上传文档
- `POST /api/v1/documents/text` - 提交文本
- `POST /api/v1/documents/analyze` - AI 分析
- `GET /api/v1/documents/{session_id}` - 获取会话详情

### 模板管理

- `GET /api/v1/templates` - 模板列表
- `POST /api/v1/templates` - 创建模板
- `GET /api/v1/templates/{id}` - 获取模板详情
- `PUT /api/v1/templates/{id}` - 更新模板
- `DELETE /api/v1/templates/{id}` - 删除模板
- `POST /api/v1/templates/{id}/fields` - 添加字段
- `PUT /api/v1/templates/{id}/fields/{fid}` - 更新字段
- `DELETE /api/v1/templates/{id}/fields/{fid}` - 删除字段

### 导出

- `POST /api/v1/export/{session_id}` - 导出文档

### 系统

- `GET /api/v1/health` - 健康检查

## 🧪 测试

```bash
cd backend
pytest tests/ -v
```

## 📄 许可证

MIT License
