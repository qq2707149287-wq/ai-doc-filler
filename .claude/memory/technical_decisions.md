# 技术决策记录

> 创建于：2026-04-02

## AI 模型选择

- **最终选择**：qwen/qwen3-plus-preview:free
- **原因**：主人已有 OpenRouter 配置，免费，中文理解能力强
- **变更**：原需求文档提到 Gemini Flash，已在 6040 访谈中确认改为 qwen3

## MVP 范围决策

1. **不需要用户登录** - 开箱即用，模板数据本地 SQLite 存储
2. **不支持批量处理** - Phase 2 再做
3. **不支持自动模板识别** - Phase 2 再做
4. **不支持 Excel/PPT/图片 OCR** - Phase 2 再做

## 部署架构

- **最终方案**：Docker Compose 两服务（Frontend+Nginx, Backend+FastAPI）
- **简化点**：去掉了独立的 nginx 容器，frontend 镜像内置 nginx
- **数据库**：SQLite + volume 持久化

## 数据库

- **选型**：SQLite（MVP 足够，零配置）
- **ORM**：SQLAlchemy 2
- **迁移**：Alembic
- **路径**：./ai_doc_filler.db（测试用）

## 前端状态管理

- **方案**：React Context + useReducer
- **全局状态**：currentFile, extractedText, aiResult, selectedTemplate, isProcessing, error

## 重要修复记录

1. **测试数据库问题** - conftest.py 创建 setup_database fixture 解决 lifespan 不触发的问题
2. **文档冲突** - 修复了 0090 部署架构中 nginx 服务重复的问题
3. **TypeScript 类型** - TemplateFieldInput 改为所有字段可选，解决表单字段类型不匹配
