from io import BytesIO


def test_health_check(client):
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    data = response.json()
    assert data["code"] == 200
    assert data["data"]["status"] == "healthy"


def test_list_templates_empty(client):
    response = client.get("/api/v1/templates")
    assert response.status_code == 200
    data = response.json()
    assert data["code"] == 200
    assert data["data"] == []


def test_create_template(client):
    response = client.post(
        "/api/v1/templates",
        json={
            "name": "测试模板",
            "description": "测试描述",
            "fields": [
                {
                    "field_name": "company_name",
                    "field_label": "公司名称",
                    "field_type": "text",
                    "is_required": True,
                }
            ],
        },
    )
    assert response.status_code == 200
    data = response.json()
    assert data["data"]["name"] == "测试模板"
    assert len(data["data"]["fields"]) == 1


def test_create_and_get_template(client):
    create_resp = client.post("/api/v1/templates", json={"name": "获取测试", "fields": []})
    template_id = create_resp.json()["data"]["id"]
    get_resp = client.get(f"/api/v1/templates/{template_id}")
    assert get_resp.status_code == 200
    assert get_resp.json()["data"]["name"] == "获取测试"


def test_delete_template(client):
    create_resp = client.post("/api/v1/templates", json={"name": "删除测试", "fields": []})
    template_id = create_resp.json()["data"]["id"]
    delete_resp = client.delete(f"/api/v1/templates/{template_id}")
    assert delete_resp.status_code == 200
    get_resp = client.get(f"/api/v1/templates/{template_id}")
    assert get_resp.status_code == 404


def test_upload_unsupported_format(client):
    response = client.post(
        "/api/v1/documents/upload",
        files={"file": ("test.xlsx", BytesIO(b"fake"), "application/vnd.ms-excel")},
    )
    assert response.status_code == 415


def test_submit_text(client):
    response = client.post("/api/v1/documents/text", json={"text": "这是一段测试文本"})
    assert response.status_code == 200
    data = response.json()
    assert data["data"]["session_id"] is not None
    assert data["data"]["extracted_text"] == "这是一段测试文本"


def test_get_session_not_found(client):
    response = client.get("/api/v1/documents/99999")
    assert response.status_code == 404


def test_export_no_result(client):
    submit_resp = client.post("/api/v1/documents/text", json={"text": "测试"})
    session_id = submit_resp.json()["data"]["session_id"]
    response = client.post(f"/api/v1/export/{session_id}", json={"format": "pdf"})
    assert response.status_code == 400


def test_export_unsupported_format(client):
    submit_resp = client.post("/api/v1/documents/text", json={"text": "测试"})
    session_id = submit_resp.json()["data"]["session_id"]
    response = client.post(f"/api/v1/export/{session_id}", json={"format": "xlsx"})
    assert response.status_code == 400
