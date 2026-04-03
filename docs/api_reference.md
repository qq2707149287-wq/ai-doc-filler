# AI Doc Filler API 参考文档

> 本文档由 8010-api-doc-generator 从实际代码自动生成
> 生成时间：2026-04-03

## 概述

AI Doc Filler API 基于 FastAPI 构建，提供 RESTful 接口，支持文档上传、AI 分析、模板管理和导出功能。

**基础 URL**: `http://localhost:8000`

**统一响应格式**:
```json
{
  "code": 200,
  "message": "success",
  "data": {}
}
```

---

## 文档处理

### POST /api/v1/documents/upload

上传文档并提取文本内容。

**请求**:
- Content-Type: `multipart/form-data`
- Body: `file` (文件, 必填)

**支持格式**: PDF, DOCX, TXT

**响应**:
```json
{
  "code": 200,
  "message": "success",
  "data": {
    "session_id": 1,
    "extracted_text": "提取的文本内容..."
  }
}
```

---

### POST /api/v1/documents/text

直接提交文本进行分析。

**请求**:
```json
{
  "text": "直接粘贴的文本内容...",
  "template_id": 1
}
```

**响应**:
```json
{
  "code": 200,
  "message": "success",
  "data": {
    "session_id": 1,
    "extracted_text": "提交的文本..."
  }
}
```

---

### POST /api/v1/documents/analyze

提交文本进行 AI 分析。

**请求**:
```json
{
  "session_id": 1,
  "template_id": 1,
  "text": "待分析的文本..."
}
```

**响应**:
```json
{
  "code": 200,
  "message": "success",
  "data": {
    "session_id": 1,
    "fields": [
      {
        "field_name": "company_name",
        "field_label": "公司名称",
        "value": "示例公司",
        "confidence": 0.95
      }
    ]
  }
}
```

---

### GET /api/v1/documents/{session_id}

获取会话详情和 AI 分析结果。

**路径参数**:
- `session_id`: 会话 ID

**响应**:
```json
{
  "code": 200,
  "message": "success",
  "data": {
    "id": 1,
    "status": "done",
    "input_text": "...",
    "result_data": [...],
    "created_at": "2026-04-01T10:00:00",
    "finished_at": "2026-04-01T10:00:15"
  }
}
```

---

## 模板管理

### GET /api/v1/templates

获取模板列表。

**响应**:
```json
{
  "code": 200,
  "message": "success",
  "data": [
    {
      "id": 1,
      "name": "合同模板",
      "description": "标准合同填写模板",
      "field_count": 8,
      "created_at": "2026-04-01T10:00:00"
    }
  ]
}
```

---

### POST /api/v1/templates

创建模板。

**请求**:
```json
{
  "name": "合同模板",
  "description": "标准合同填写模板",
  "fields": [
    {
      "field_name": "company_name",
      "field_label": "公司名称",
      "field_type": "text",
      "is_required": true,
      "sort_order": 1
    }
  ]
}
```

**响应**:
```json
{
  "code": 200,
  "message": "success",
  "data": {
    "id": 1,
    "name": "合同模板",
    "fields": [...]
  }
}
```

---

### GET /api/v1/templates/{template_id}

获取模板详情（含字段）。

---

### PUT /api/v1/templates/{template_id}

更新模板。

---

### DELETE /api/v1/templates/{template_id}

删除模板。

---

### POST /api/v1/templates/{template_id}/fields

为模板添加字段。

**请求**:
```json
{
  "field_name": "company_name",
  "field_label": "公司名称",
  "field_type": "text",
  "is_required": true,
  "sort_order": 1
}
```

---

### PUT /api/v1/templates/{template_id}/fields/{field_id}

更新模板字段。

---

### DELETE /api/v1/templates/{template_id}/fields/{field_id}

删除模板字段。

---

## 导出

### POST /api/v1/export/{session_id}

导出填充后的文档。

**路径参数**:
- `session_id`: 会话 ID

**查询参数**:
- `format`: 导出格式 (`pdf` 或 `docx`)

**响应**: 文件流下载

---

## 健康检查

### GET /api/v1/health

服务健康检查。

**响应**:
```json
{
  "code": 200,
  "message": "ok",
  "data": {
    "status": "healthy",
    "version": "1.0.0"
  }
}
```

---

## 错误码

| 错误码 | 说明 |
|--------|------|
| 200 | 成功 |
| 400 | 请求参数错误 |
| 404 | 资源不存在 |
| 413 | 文件过大 |
| 415 | 不支持的格式 |
| 422 | 处理失败（如 AI 分析失败）|
| 500 | 服务器内部错误 |

---

## OpenAPI 规范

完整规范文件：
- [openapi.json](openapi.json) - JSON 格式
- [openapi.yaml](openapi.yaml) - YAML 格式
