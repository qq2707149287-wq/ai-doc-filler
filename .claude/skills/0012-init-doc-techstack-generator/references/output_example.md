# 输出范例：PDF 转网页展示系统技术栈文档

> 以下是一份符合 0012 规范的完整高质量技术栈文档输出示例，供生成时对照参考。

---

# 前端技术栈

## Web 框架
### 纯 HTML + CSS + JS
纯 HTML+CSS+JS 方案消除了对 Node.js 生态系统的依赖，无需 npm、package.json 等构建工具，极大简化了项目结构。所有前端文件可直接由 Uvicorn 静态服务能力分发，无需独立的前端构建流程。考虑中国大陆网络环境，外部资源优先引用 CDNJS 提供的加速链路，确保访问稳定。

# 后端技术栈

## API 框架
### FastAPI
FastAPI 基于 Python 类型注解自动生成 OpenAPI 文档，具备高性能的异步请求处理能力。结合 Pydantic V2 提供强类型的请求/响应数据校验，大幅降低 PDF 文档解析过程中的数据格式错误风险。

## ASGI 服务器
### Uvicorn
Uvicorn 在本项目中承担双重职责：作为高性能 ASGI 服务器驱动 FastAPI 后端；同时直接分发 `static/` 目录下的 HTML、CSS、JS 静态文件。这一组合彻底消除了对 Nginx 或独立前端服务的依赖，单一进程即可完整运行整个服务，极大简化部署架构。

## PDF 处理
### PDF.js
PDF.js 在浏览器侧处理 PDF 解析，提取可选中的文字内容，避免将敏感文件上传至服务端。支持流式加载大型文档，结合 Web Worker 避免阻塞主线程。

### Tesseract.js
针对扫描版 PDF（纯图片型），Tesseract.js 提供离线 OCR 文字识别能力，支持中英文混合内容提取，无需依赖外部 OCR API 服务。

# 数据库

## 文档存储
### SQLite
项目初期采用 SQLite 存储文档转换记录和会话历史，无需独立数据库进程，单文件即可持久化所有数据。随业务增长可平滑迁移至 PostgreSQL，SQLAlchemy ORM 层保证了数据库无关性。

# 部署

## 容器化
### Docker（单一 Dockerfile）
采用单一 Dockerfile 集成所有组件：Python 环境、FastAPI 后端、PDF 处理依赖及前端静态文件均打包至同一镜像。Uvicorn 同时提供静态文件服务，无需额外配置 Nginx，CI/CD 流程仅需维护一个镜像，极大简化了运维复杂度。
