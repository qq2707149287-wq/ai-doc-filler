"""
AI Doc Filler API 测试用例
由 8020-api-test-mock-generator 自动生成
生成时间：2026-04-03
"""

import pytest
import json
from io import BytesIO


class TestHealthAPI:
    """健康检查接口测试"""

    def test_health_check(self, client):
        """测试健康检查接口返回正常"""
        response = client.get("/api/v1/health")
        assert response.status_code == 200
        data = response.json()
        assert data["code"] == 200
        assert data["data"]["status"] == "healthy"


class TestDocumentUpload:
    """文档上传接口测试"""

    def test_upload_pdf_success(self, client):
        """测试上传 PDF 文件成功"""
        file_content = b"Mock PDF content"
        files = {"file": ("test.pdf", BytesIO(file_content), "application/pdf")}
        response = client.post("/api/v1/documents/upload", files=files)
        assert response.status_code == 200
        data = response.json()
        assert data["code"] == 200
        assert "session_id" in data["data"]
        assert "extracted_text" in data["data"]

    def test_upload_unsupported_format(self, client):
        """测试上传不支持的格式返回错误"""
        file_content = b"Mock content"
        files = {"file": ("test.xlsx", BytesIO(file_content), "application/vnd.ms-excel")}
        response = client.post("/api/v1/documents/upload", files=files)
        assert response.status_code == 415

    def test_upload_no_file(self, client):
        """测试不上传文件返回错误"""
        response = client.post("/api/v1/documents/upload")
        assert response.status_code == 422


class TestDocumentText:
    """文本提交接口测试"""

    def test_submit_text_success(self, client):
        """测试提交文本成功"""
        response = client.post(
            "/api/v1/documents/text",
            json={"text": "这是一段测试文本内容"}
        )
        assert response.status_code == 200
        data = response.json()
        assert data["code"] == 200
        assert "session_id" in data["data"]

    def test_submit_text_empty(self, client):
        """测试提交空文本返回错误"""
        response = client.post(
            "/api/v1/documents/text",
            json={"text": ""}
        )
        assert response.status_code == 422


class TestDocumentAnalyze:
    """AI 分析接口测试"""

    def test_analyze_session_not_found(self, client):
        """测试分析不存在的会话返回错误"""
        response = client.post(
            "/api/v1/documents/analyze",
            json={"session_id": 9999, "text": "测试文本"}
        )
        assert response.status_code == 404


class TestSessionDetail:
    """会话详情接口测试"""

    def test_get_session_not_found(self, client):
        """测试获取不存在的会话返回错误"""
        response = client.get("/api/v1/documents/9999")
        assert response.status_code == 404

    def test_get_session_success(self, client):
        """测试获取会话详情成功"""
        # 先创建一个会话
        response = client.post(
            "/api/v1/documents/text",
            json={"text": "测试文本"}
        )
        session_id = response.json()["data"]["session_id"]
        
        # 获取会话详情
        response = client.get(f"/api/v1/documents/{session_id}")
        assert response.status_code == 200
        data = response.json()
        assert data["data"]["id"] == session_id


class TestTemplateAPI:
    """模板管理接口测试"""

    def test_list_templates_empty(self, client):
        """测试获取空模板列表"""
        response = client.get("/api/v1/templates")
        assert response.status_code == 200
        data = response.json()
        assert data["code"] == 200
        assert isinstance(data["data"], list)

    def test_create_template_success(self, client):
        """测试创建模板成功"""
        response = client.post(
            "/api/v1/templates",
            json={
                "name": "测试模板",
                "description": "这是一个测试模板",
                "fields": [
                    {
                        "field_name": "company_name",
                        "field_label": "公司名称",
                        "field_type": "text",
                        "is_required": True,
                        "sort_order": 1
                    }
                ]
            }
        )
        assert response.status_code == 200
        data = response.json()
        assert data["code"] == 200
        assert data["data"]["name"] == "测试模板"

    def test_create_template_without_fields(self, client):
        """测试创建不带字段的模板"""
        response = client.post(
            "/api/v1/templates",
            json={
                "name": "空模板",
                "description": "没有字段的模板"
            }
        )
        assert response.status_code == 200

    def test_get_template_not_found(self, client):
        """测试获取不存在的模板"""
        response = client.get("/api/v1/templates/9999")
        assert response.status_code == 404

    def test_get_template_success(self, client):
        """测试获取模板详情成功"""
        # 先创建模板
        create_response = client.post(
            "/api/v1/templates",
            json={"name": "详情测试模板"}
        )
        template_id = create_response.json()["data"]["id"]
        
        # 获取详情
        response = client.get(f"/api/v1/templates/{template_id}")
        assert response.status_code == 200
        data = response.json()
        assert data["data"]["name"] == "详情测试模板"

    def test_update_template_success(self, client):
        """测试更新模板成功"""
        # 先创建模板
        create_response = client.post(
            "/api/v1/templates",
            json={"name": "原名称"}
        )
        template_id = create_response.json()["data"]["id"]
        
        # 更新
        response = client.put(
            f"/api/v1/templates/{template_id}",
            json={"name": "新名称", "description": "新描述"}
        )
        assert response.status_code == 200
        data = response.json()
        assert data["data"]["name"] == "新名称"

    def test_delete_template_success(self, client):
        """测试删除模板成功"""
        # 先创建模板
        create_response = client.post(
            "/api/v1/templates",
            json={"name": "待删除模板"}
        )
        template_id = create_response.json()["data"]["id"]
        
        # 删除
        response = client.delete(f"/api/v1/templates/{template_id}")
        assert response.status_code == 200
        
        # 确认删除
        get_response = client.get(f"/api/v1/templates/{template_id}")
        assert get_response.status_code == 404


class TestTemplateFieldAPI:
    """模板字段管理接口测试"""

    def test_add_field_success(self, client):
        """测试为模板添加字段成功"""
        # 先创建模板
        create_response = client.post(
            "/api/v1/templates",
            json={"name": "字段测试模板"}
        )
        template_id = create_response.json()["data"]["id"]
        
        # 添加字段
        response = client.post(
            f"/api/v1/templates/{template_id}/fields",
            json={
                "field_name": "test_field",
                "field_label": "测试字段",
                "field_type": "text",
                "is_required": True,
                "sort_order": 1
            }
        )
        assert response.status_code == 200
        data = response.json()
        assert data["data"]["field_name"] == "test_field"

    def test_update_field_success(self, client):
        """测试更新字段成功"""
        # 先创建模板和字段
        create_response = client.post(
            "/api/v1/templates",
            json={
                "name": "更新字段模板",
                "fields": [{"field_name": "old", "field_label": "旧", "field_type": "text"}]
            }
        )
        template_id = create_response.json()["data"]["id"]
        field_id = create_response.json()["data"]["fields"][0]["id"]
        
        # 更新字段
        response = client.put(
            f"/api/v1/templates/{template_id}/fields/{field_id}",
            json={
                "field_name": "updated",
                "field_label": "已更新",
                "field_type": "text"
            }
        )
        assert response.status_code == 200

    def test_delete_field_success(self, client):
        """测试删除字段成功"""
        # 先创建模板和字段
        create_response = client.post(
            "/api/v1/templates",
            json={
                "name": "删除字段模板",
                "fields": [{"field_name": "todelete", "field_label": "待删除", "field_type": "text"}]
            }
        )
        template_id = create_response.json()["data"]["id"]
        field_id = create_response.json()["data"]["fields"][0]["id"]
        
        # 删除字段
        response = client.delete(f"/api/v1/templates/{template_id}/fields/{field_id}")
        assert response.status_code == 200


class TestExportAPI:
    """导出接口测试"""

    def test_export_session_not_found(self, client):
        """测试导出不存在的会话返回错误"""
        response = client.post("/api/v1/export/9999?format=pdf")
        assert response.status_code == 404

    def test_export_no_result(self, client):
        """测试导出没有分析结果的会话返回错误"""
        # 创建会话但不做分析
        create_response = client.post(
            "/api/v1/documents/text",
            json={"text": "测试"}
        )
        session_id = create_response.json()["data"]["session_id"]
        
        # 尝试导出
        response = client.post(f"/api/v1/export/{session_id}?format=pdf")
        assert response.status_code == 400

    def test_export_unsupported_format(self, client):
        """测试不支持的导出格式返回错误"""
        # 创建并分析会话
        create_response = client.post(
            "/api/v1/documents/text",
            json={"text": "测试"}
        )
        session_id = create_response.json()["data"]["session_id"]
        
        # 直接设置结果（绕过 AI 分析）
        from app.models.database import SessionLocal
        db = SessionLocal()
        session = db.query(__import__("app.models.session_model", fromlist=["Session"]).Session).filter_by(id=session_id).first()
        if session:
            session.result_data = '[{"field_name":"test","field_label":"测试","value":"值"}]'
            session.status = "done"
            db.commit()
        db.close()
        
        # 尝试不支持的格式
        response = client.post(f"/api/v1/export/{session_id}?format=xlsx")
        assert response.status_code == 400
