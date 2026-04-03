import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.models.database import Base, engine, get_db
from app.models.template import Template
from app.models.session_model import TemplateField, Session


@pytest.fixture(autouse=True)
def setup_database():
    """每次测试前创建所有表"""
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


@pytest.fixture
def client():
    """提供测试客户端"""

    def override_get_db():
        from app.models.database import SessionLocal

        db = SessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()
