"""
Todo REST API - 展示用
Flask应用，提供待办事项的CRUD操作
"""
from flask import Flask, jsonify, request
from datetime import datetime
from typing import Optional, List

app = Flask(__name__)

# 内存存储
todos = []
next_id = 1

# ============ 工具函数 ============

def find_todo(todo_id: int) -> Optional[dict]:
    """根据ID查找待办事项"""
    for todo in todos:
        if todo["id"] == todo_id:
            return todo
    return None

def validate_todo_data(data: dict) -> tuple[bool, str]:
    """验证待办事项数据"""
    if "title" not in data or not data["title"].strip():
        return False, "title字段必填且不能为空"
    if "completed" in data and not isinstance(data["completed"], bool):
        return False, "completed必须是布尔值"
    return True, ""

# ============ 路由 ============

@app.route("/health", methods=["GET"])
def health_check():
    """健康检查"""
    return jsonify({"status": "ok", "timestamp": datetime.now().isoformat()})

@app.route("/todos", methods=["GET"])
def get_todos():
    """获取所有待办事项"""
    return jsonify({"todos": todos, "count": len(todos)})

@app.route("/todos/<int:todo_id>", methods=["GET"])
def get_todo(todo_id: int):
    """获取单个待办事项"""
    todo = find_todo(todo_id)
    if not todo:
        return jsonify({"error": "not_found", "message": f"待办事项 {todo_id} 不存在"}), 404
    return jsonify(todo)

@app.route("/todos", methods=["POST"])
def create_todo():
    """创建待办事项"""
    global next_id

    data = request.get_json()
    if not data:
        return jsonify({"error": "bad_request", "message": "请求体不能为空"}), 400

    valid, msg = validate_todo_data(data)
    if not valid:
        return jsonify({"error": "validation_error", "message": msg}), 400

    todo = {
        "id": next_id,
        "title": data["title"].strip(),
        "description": data.get("description", ""),
        "completed": data.get("completed", False),
        "created_at": datetime.now().isoformat()
    }
    todos.append(todo)
    next_id += 1

    return jsonify(todo), 201

@app.route("/todos/<int:todo_id>", methods=["PUT"])
def update_todo(todo_id: int):
    """更新待办事项"""
    todo = find_todo(todo_id)
    if not todo:
        return jsonify({"error": "not_found", "message": f"待办事项 {todo_id} 不存在"}), 404

    data = request.get_json()
    if not data:
        return jsonify({"error": "bad_request", "message": "请求体不能为空"}), 400

    if "title" in data:
        if not data["title"].strip():
            return jsonify({"error": "validation_error", "message": "title不能为空"}), 400
        todo["title"] = data["title"].strip()

    if "description" in data:
        todo["description"] = data["description"]

    if "completed" in data:
        if not isinstance(data["completed"], bool):
            return jsonify({"error": "validation_error", "message": "completed必须是布尔值"}), 400
        todo["completed"] = data["completed"]

    return jsonify(todo)

@app.route("/todos/<int:todo_id>", methods=["DELETE"])
def delete_todo(todo_id: int):
    """删除待办事项"""
    global todos
    todo = find_todo(todo_id)
    if not todo:
        return jsonify({"error": "not_found", "message": f"待办事项 {todo_id} 不存在"}), 404

    todos = [t for t in todos if t["id"] != todo_id]
    return jsonify({"message": f"待办事项 {todo_id} 已删除"})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)