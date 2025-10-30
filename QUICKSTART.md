# 快速启动指南

## 🚀 5分钟快速体验

### 步骤 1: 启动后端（必需）

```bash
# 进入后端目录
cd /home/ubuntu/ocr/code/backend

# 安装依赖（首次运行）
pip install -r requirements.txt

# 启动服务
python app/main.py
```

✅ 后端启动成功！访问 http://localhost:8000/api/docs 查看API文档

### 步骤 2: 测试 API（推荐）

在新终端中测试：

```bash
# 测试健康检查
curl http://localhost:8000/api/v1/health

# 上传测试图片（替换为你的图片路径）
curl -X POST "http://localhost:8000/api/v1/upload" \
  -F "file=@/path/to/your/image.jpg"

# 会返回 file_id，记录下来
```

### 步骤 3: 运行单元测试

```bash
cd /home/ubuntu/ocr/code/backend

# 运行所有测试
pytest -v

# 运行特定测试
pytest tests/test_api/test_health.py -v
```

**测试结果**: ✅ 17 个测试全部通过！

### 步骤 4: 启动前端（可选）

```bash
# 进入前端目录
cd /home/ubuntu/ocr/code/frontend

# 安装依赖（首次运行）
npm install

# 启动开发服务器
npm run dev
```

访问 http://localhost:3000 体验完整功能

---

## 📝 完整功能测试流程

### 使用 API 测试（推荐初学者）

#### 1. 上传文件

```bash
curl -X POST "http://localhost:8000/api/v1/upload" \
  -F "file=@test.jpg"
```

响应示例：
```json
{
  "success": true,
  "file_id": "abc-123-def",
  "filename": "test.jpg",
  "file_size": 12345,
  "message": "File uploaded successfully"
}
```

#### 2. 提交 OCR 识别

```bash
curl -X POST "http://localhost:8000/api/v1/recognize" \
  -H "Content-Type: application/json" \
  -d '{
    "file_id": "abc-123-def",
    "options": {
      "language": "en",
      "output_format": "markdown"
    }
  }'
```

响应示例：
```json
{
  "success": true,
  "task_id": "xyz-789-uvw",
  "status": "pending",
  "message": "Task submitted for processing"
}
```

#### 3. 查询任务状态（等待3秒后）

```bash
# 等待几秒让任务处理完成
sleep 3

# 查询状态
curl "http://localhost:8000/api/v1/recognize/xyz-789-uvw/status"
```

响应示例：
```json
{
  "task_id": "xyz-789-uvw",
  "status": "completed",
  "progress": 100,
  "result": {
    "text": "识别出的文本内容...",
    "markdown": "# 识别出的文本\n\n内容...",
    "confidence": 0.95,
    "char_count": 234
  }
}
```

#### 4. 获取识别结果

```bash
# 获取 Markdown 格式
curl "http://localhost:8000/api/v1/recognize/xyz-789-uvw/result?format=markdown"

# 获取纯文本
curl "http://localhost:8000/api/v1/recognize/xyz-789-uvw/result?format=text"
```

---

## 🧪 测试统计

| 测试类别 | 测试数量 | 状态 |
|---------|----------|------|
| 健康检查 | 2 | ✅ 通过 |
| 文件上传 | 5 | ✅ 通过 |
| OCR识别 | 4 | ✅ 通过 |
| 任务管理 | 6 | ✅ 通过 |
| **总计** | **17** | **✅ 全部通过** |

---

## 📊 项目统计

- **后端代码**: ~2000 行 Python
- **前端代码**: ~500 行 TypeScript/React
- **测试覆盖**: 17 个单元测试
- **API 端点**: 11 个
- **文档**: 3 个详细文档 + README

---

## 🎯 核心功能验证

### ✅ 已实现功能

- [x] 文件上传（JPG、PNG、PDF、TIFF）
- [x] OCR 识别（Mock 模式）
- [x] 任务管理和进度跟踪
- [x] 多格式结果输出（Markdown、Text、JSON）
- [x] RESTful API 设计
- [x] 完整的单元测试
- [x] API 自动文档
- [x] 错误处理
- [x] 日志记录

### 🔄 可扩展功能（参考设计文档）

- [ ] 真实 DeepSeek-OCR 模型集成
- [ ] Celery 异步任务队列
- [ ] Redis 缓存
- [ ] PostgreSQL 数据库
- [ ] MinIO/S3 对象存储
- [ ] 用户认证和授权
- [ ] 批量文件处理
- [ ] Docker 容器化部署

---

## 🐛 故障排查

### 问题: 端口被占用

```bash
# 查看端口占用
lsof -i :8000

# 杀死进程
kill -9 <PID>
```

### 问题: 依赖安装失败

```bash
# 升级 pip
pip install --upgrade pip

# 使用国内镜像
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
```

### 问题: 测试失败

```bash
# 清理缓存
rm -rf __pycache__ .pytest_cache

# 重新运行
pytest -v --tb=short
```

---

## 📚 更多资源

- **完整文档**: `/home/ubuntu/ocr/code/README.md`
- **后端文档**: `/home/ubuntu/ocr/code/backend/README.md`
- **前端文档**: `/home/ubuntu/ocr/code/frontend/README.md`
- **设计文档**: `/home/ubuntu/ocr/docs/`
  - `backend-design.md` - 后端详细设计
  - `ui-design-mvp.md` - 前端UI设计
  - `plan.md` - 项目计划书

- **API 文档**: http://localhost:8000/api/docs （服务启动后访问）

---

## 💡 下一步

1. **体验完整流程**: 启动后端 → 测试API → 查看结果
2. **运行测试**: 确保所有功能正常
3. **尝试前端**: 启动前端应用体验UI
4. **阅读设计文档**: 了解架构和扩展方案
5. **集成真实OCR**: 参考设计文档集成 DeepSeek-OCR 模型

---

**祝你使用愉快！🎉**

有问题请参考 README.md 或查看测试用例。
