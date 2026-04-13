# Todo REST API 文档

## 基础信息
- 基础URL: `http://localhost:5000`
- 数据格式: JSON

## API 端点

### 健康检查
- `GET /health` - 返回服务状态

### 待办事项
- `GET /todos` - 获取所有待办事项
- `GET /todos/{id}` - 获取单个待办事项
- `POST /todos` - 创建待办事项
- `PUT /todos/{id}` - 更新待办事项
- `DELETE /todos/{id}` - 删除待办事项

## 示例

### 创建待办事项
```bash
curl -X POST http://localhost:5000/todos \
  -H "Content-Type: application/json" \
  -d '{"title": "买牛奶", "description": "早餐用"}'
```

### 获取所有待办事项
```bash
curl http://localhost:5000/todos
```