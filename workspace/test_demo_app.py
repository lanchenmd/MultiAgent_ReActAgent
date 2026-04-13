"""
Todo REST API 单元测试
"""
import pytest
import sys
import os

# 添加父目录到路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from demo_app import app

@pytest.fixture
def client():
    """创建测试客户端"""
    app.config["TESTING"] = True
    with app.test_client() as client:
        yield client

@pytest.fixture
def sample_todo(client):
    """创建示例待办事项"""
    response = client.post("/todos", json={
        "title": "测试待办",
        "description": "测试描述"
    })
    return response.get_json()

class TestHealthCheck:
    """健康检查测试"""

    def test_health_check(self, client):
        response = client.get("/health")
        assert response.status_code == 200
        data = response.get_json()
        assert data["status"] == "ok"
        assert "timestamp" in data

class TestCreateTodo:
    """创建待办事项测试"""

    def test_create_todo_success(self, client):
        response = client.post("/todos", json={
            "title": "新待办",
            "description": "描述"
        })
        assert response.status_code == 201
        data = response.get_json()
        assert data["title"] == "新待办"
        assert data["completed"] is False

    def test_create_todo_missing_title(self, client):
        response = client.post("/todos", json={"description": "描述"})
        assert response.status_code == 400
        assert "title" in response.get_json()["message"]

    def test_create_todo_empty_title(self, client):
        response = client.post("/todos", json={"title": "   "})
        assert response.status_code == 400

class TestGetTodos:
    """获取待办事项测试"""

    def test_get_all_todos(self, client):
        response = client.get("/todos")
        assert response.status_code == 200
        data = response.get_json()
        assert "todos" in data
        assert "count" in data

    def test_get_todo_by_id(self, client, sample_todo):
        todo_id = sample_todo["id"]
        response = client.get(f"/todos/{todo_id}")
        assert response.status_code == 200
        assert response.get_json()["id"] == todo_id

    def test_get_todo_not_found(self, client):
        response = client.get("/todos/99999")
        assert response.status_code == 404

class TestUpdateTodo:
    """更新待办事项测试"""

    def test_update_todo(self, client, sample_todo):
        todo_id = sample_todo["id"]
        response = client.put(f"/todos/{todo_id}", json={
            "title": "更新后的标题",
            "completed": True
        })
        assert response.status_code == 200
        data = response.get_json()
        assert data["title"] == "更新后的标题"
        assert data["completed"] is True

class TestDeleteTodo:
    """删除待办事项测试"""

    def test_delete_todo(self, client, sample_todo):
        todo_id = sample_todo["id"]
        response = client.delete(f"/todos/{todo_id}")
        assert response.status_code == 200

        # 验证已删除
        response = client.get(f"/todos/{todo_id}")
        assert response.status_code == 404