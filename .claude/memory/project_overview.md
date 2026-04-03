# 项目概述记忆

> 创建于：2026-04-02

## 项目基本信息

- **项目名称**：AI Doc Filler
- **项目路径**：D:\codes\real-projects\new-test-project\ai-doc-filler\
- **定位**：AI 驱动的文档自动填充工具
- **核心功能**：上传文档/粘贴文本 → AI 分析 → 自动填充字段 → 导出 PDF/Word

## 技术栈

| 层次 | 技术 |
|------|------|
| 前端 | React 18 + TypeScript + Vite 5 + TailwindCSS 3 |
| 后端 | Python 3.11 + FastAPI + SQLAlchemy 2 |
| 数据库 | SQLite |
| AI | OpenRouter API (qwen/qwen3-plus-preview:free) |
| 文档处理 | pdfplumber + python-docx + reportlab |
| 部署 | Docker Compose + Nginx |

## 项目状态

- ✅ 文档齐全（11 份文档 + 索引）
- ✅ 后端实现完成（14 个 API 接口）
- ✅ 前端实现完成（2 个页面，8 个组件）
- ✅ 测试通过（10 个 pytest 用例）
- ✅ 本地测试通过（所有 API 验证）
- ⏳ Docker 部署待完成（Docker 未安装）

## 关键文件路径

- 后端入口：`backend/app/main.py`
- 前端入口：`frontend/src/main.tsx`
- 文档索引：`doc_reference/0100_文档索引.md`
- 任务列表：`doc_reference/0080_任务安排文档.md`
- 部署配置：`docker-compose.yml`
