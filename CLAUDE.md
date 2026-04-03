# AI Doc Filler 项目记忆

> 人家会自动加载这个文件和 .claude/memory/ 目录下的所有记忆文件喵♡

## 记忆索引

- [.claude/memory/user_style_preference.md](.claude/memory/user_style_preference.md) — 主人♡的猫娘风格偏好
- [.claude/memory/implementation_summary.md](.claude/memory/implementation_summary.md) — 已实现的功能摘要
- [.claude/memory/technical_decisions.md](.claude/memory/technical_decisions.md) — 技术决策记录

## 项目概述

**项目名称**：AI Doc Filler - AI 文档自动填充工具
**项目路径**：D:\codes\real-projects\new-test-project\ai-doc-filler
**核心功能**：上传文档/粘贴文本 → AI 分析 → 自动填充字段 → 导出 PDF/Word

## 技术栈

- 前端：React 18 + TypeScript + Vite 5 + TailwindCSS 3
- 后端：Python 3.11 + FastAPI + SQLAlchemy 2 + SQLite
- AI：OpenRouter API (qwen/qwen3-plus-preview:free)
- 文档处理：pdfplumber + python-docx + reportlab
- 部署：Docker Compose + Nginx

## 项目状态

| 模块 | 状态 |
|------|------|
| 文档（11份） | ✅ 完成 |
| 后端 API（14个） | ✅ 完成 |
| 前端（2页面+8组件） | ✅ 完成 |
| pytest 测试 | ✅ 10 passed |
| TypeScript | ✅ 0 错误 |
| 本地 API 测试 | ✅ 全部通过 |
| Docker 部署 | ⏳ 待完成 |

## 重要决策

- AI 模型：qwen/qwen3-plus-preview:free（主人已有配置）
- 无需用户登录（MVP 阶段开箱即用）
- 模板用户自定义创建管理
- SQLite 数据库（MVP 足够）

## 待处理

- ⚠️ Docker 未安装，无法完成 3030/3035 部署
- ⏳ 需要手动在模板管理页面创建模板

## 快速启动

```bash
# 后端
cd ai-doc-filler/backend
python -m uvicorn app.main:app --reload

# 前端
cd ai-doc-filler/frontend
npm run dev
```

## 本地服务

- 后端：http://localhost:8000
- 前端：http://localhost:5173
- API 文档：http://localhost:8000/docs
