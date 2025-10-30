# DeepSeek-OCR Backend

基于 DeepSeek-OCR 的企业级 OCR 服务后端。

## 功能特性

- ✅ 文件上传（支持 JPG、PNG、PDF、TIFF）
- ✅ OCR 文字识别（Mock模式/真实模式）
- ✅ 任务管理和进度跟踪
- ✅ RESTful API
- ✅ 自动生成 API 文档
- ✅ SQLite 数据库（开发）/ PostgreSQL（生产）
- ✅ 单元测试

## 技术栈

- **FastAPI** - 高性能 Web 框架
- **SQLAlchemy** - ORM
- **Pydantic** - 数据验证
- **Pillow** - 图像处理
- **Pytest** - 测试框架

## 快速开始

### 1. 安装依赖

```bash
cd /home/ubuntu/ocr/code/backend

# 创建虚拟环境
python -m venv venv

# 激活虚拟环境
source venv/bin/activate  # Linux/Mac
# 或
venv\Scripts\activate  # Windows

# 安装依赖
pip install -r requirements.txt
```

### 2. 配置环境变量

```bash
# 复制配置文件
cp .env.example .env

# 编辑 .env 文件（可选）
```

### 3. 启动服务

```bash
# 开发模式（自动重载）
python -m uvicorn app.main:app --reload --port 8000

# 或直接运行
python app/main.py
```

服务启动后访问：
- **API 文档**: http://localhost:8000/api/docs
- **ReDoc 文档**: http://localhost:8000/api/redoc
- **健康检查**: http://localhost:8000/api/v1/health

### 4. 运行测试

```bash
# 运行所有测试
pytest

# 运行指定测试文件
pytest tests/test_api/test_health.py

# 查看覆盖率
pytest --cov=app tests/

# 详细输出
pytest -v
```

## API 使用示例

### 1. 上传文件

```bash
curl -X POST "http://localhost:8000/api/v1/upload" \
  -F "file=@test_image.jpg"
```

响应：
```json
{
  "success": true,
  "file_id": "xxx-xxx-xxx",
  "filename": "test_image.jpg",
  "file_size": 12345,
  "file_url": "./storage/uploads/xxx/test_image.jpg",
  "message": "File uploaded successfully"
}
```

### 2. 提交 OCR 识别任务

```bash
curl -X POST "http://localhost:8000/api/v1/recognize" \
  -H "Content-Type: application/json" \
  -d '{
    "file_id": "xxx-xxx-xxx",
    "options": {
      "language": "en",
      "output_format": "markdown"
    }
  }'
```

响应：
```json
{
  "success": true,
  "task_id": "yyy-yyy-yyy",
  "status": "pending",
  "message": "Task submitted for processing"
}
```

### 3. 查询任务状态

```bash
curl "http://localhost:8000/api/v1/recognize/yyy-yyy-yyy/status"
```

响应：
```json
{
  "task_id": "yyy-yyy-yyy",
  "status": "completed",
  "progress": 100,
  "result": {
    "text": "识别的文本...",
    "markdown": "# 识别的文本...",
    "confidence": 0.95,
    "char_count": 234
  },
  "created_at": "2025-10-27T10:00:00Z",
  "completed_at": "2025-10-27T10:00:05Z"
}
```

### 4. 获取识别结果

```bash
# 获取 JSON 格式
curl "http://localhost:8000/api/v1/recognize/yyy-yyy-yyy/result?format=json"

# 获取 Markdown 格式
curl "http://localhost:8000/api/v1/recognize/yyy-yyy-yyy/result?format=markdown"

# 获取纯文本
curl "http://localhost:8000/api/v1/recognize/yyy-yyy-yyy/result?format=text"
```

### 5. 任务管理

```bash
# 获取任务列表
curl "http://localhost:8000/api/v1/tasks?status=completed&limit=10"

# 获取任务统计
curl "http://localhost:8000/api/v1/tasks/statistics"

# 删除任务
curl -X DELETE "http://localhost:8000/api/v1/tasks/yyy-yyy-yyy"

# 批量删除
curl -X POST "http://localhost:8000/api/v1/tasks/batch-delete" \
  -H "Content-Type: application/json" \
  -d '["task-id-1", "task-id-2"]'

# 清空已完成任务
curl -X POST "http://localhost:8000/api/v1/tasks/clear-completed"
```

## 项目结构

```
backend/
├── app/
│   ├── __init__.py
│   ├── main.py              # FastAPI 应用入口
│   ├── config.py            # 配置管理
│   │
│   ├── api/v1/              # API 路由
│   │   ├── health.py        # 健康检查
│   │   ├── upload.py        # 文件上传
│   │   ├── recognize.py     # OCR 识别
│   │   └── tasks.py         # 任务管理
│   │
│   ├── core/                # 核心模块
│   │   └── ocr_engine.py    # OCR 引擎
│   │
│   ├── models/              # 数据库模型
│   │   ├── file.py
│   │   └── task.py
│   │
│   ├── schemas/             # Pydantic 模型
│   │   ├── file.py
│   │   └── task.py
│   │
│   ├── services/            # 业务逻辑
│   │   ├── upload_service.py
│   │   ├── ocr_service.py
│   │   ├── task_service.py
│   │   └── storage_service.py
│   │
│   └── db/                  # 数据库
│       └── database.py
│
├── tests/                   # 测试
│   ├── conftest.py
│   └── test_api/
│       ├── test_health.py
│       ├── test_upload.py
│       ├── test_recognize.py
│       └── test_tasks.py
│
├── requirements.txt         # Python 依赖
├── .env.example            # 环境变量示例
└── README.md
```

## 配置说明

### 环境变量

| 变量名 | 说明 | 默认值 |
|--------|------|--------|
| `DEBUG` | 调试模式 | `True` |
| `PORT` | 服务端口 | `8000` |
| `DATABASE_URL` | 数据库连接 | `sqlite:///./ocr.db` |
| `USE_MOCK_OCR` | 使用 Mock OCR | `True` |
| `UPLOAD_DIR` | 文件上传目录 | `./storage/uploads` |
| `MAX_UPLOAD_SIZE` | 最大文件大小 | `52428800` (50MB) |

### Mock OCR vs 真实 OCR

**Mock 模式**（默认）：
- 不需要 GPU
- 快速测试和开发
- 返回模拟的识别结果

**真实模式**：
```bash
# 1. 安装 PyTorch 和 Transformers
pip install torch transformers flash-attn

# 2. 设置环境变量
USE_MOCK_OCR=False
MODEL_NAME=deepseek-ai/DeepSeek-OCR

# 3. 下载模型（首次运行会自动下载）
python -c "from app.core.ocr_engine import RealOCREngine; RealOCREngine()"
```

## 开发指南

### 添加新的 API 端点

1. 在 `app/api/v1/` 创建新的路由文件
2. 定义路由函数
3. 在 `app/main.py` 注册路由

```python
# app/api/v1/my_endpoint.py
from fastapi import APIRouter

router = APIRouter()

@router.get("/my-endpoint")
async def my_endpoint():
    return {"message": "Hello"}

# app/main.py
from app.api.v1 import my_endpoint
app.include_router(my_endpoint.router, prefix="/api/v1", tags=["My"])
```

### 添加新的数据库模型

1. 在 `app/models/` 创建模型文件
2. 继承 `Base` 类
3. 运行数据库迁移（如果使用 Alembic）

```python
from sqlalchemy import Column, String
from app.db.database import Base

class MyModel(Base):
    __tablename__ = "my_table"

    id = Column(String, primary_key=True)
    name = Column(String)
```

### 编写测试

```python
# tests/test_api/test_my_endpoint.py
def test_my_endpoint(client):
    response = client.get("/api/v1/my-endpoint")
    assert response.status_code == 200
    assert response.json()["message"] == "Hello"
```

## 性能优化

- ✅ SQLite（开发）→ PostgreSQL（生产）
- ✅ 同步处理 → Celery 异步队列
- ✅ 本地存储 → MinIO/S3 对象存储
- ✅ 单机部署 → Docker + Kubernetes

## 故障排查

### 问题：导入错误

```bash
# 确保在项目根目录
cd /home/ubuntu/ocr/code/backend

# 设置 PYTHONPATH
export PYTHONPATH=/home/ubuntu/ocr/code/backend:$PYTHONPATH
```

### 问题：数据库错误

```bash
# 删除旧数据库
rm ocr.db

# 重新启动服务（自动创建表）
python app/main.py
```

### 问题：文件上传失败

```bash
# 检查目录权限
chmod 755 storage/uploads

# 检查磁盘空间
df -h
```

## 生产部署

参考 `/home/ubuntu/ocr/docs/backend-design.md` 中的部署章节。

## License

MIT

## 联系方式

- 项目地址: /home/ubuntu/ocr/code
- 文档: /home/ubuntu/ocr/docs/
