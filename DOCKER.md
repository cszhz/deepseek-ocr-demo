# DeepSeek-OCR Docker 部署文档

本文档介绍如何使用 Docker 容器化部署 DeepSeek-OCR 应用。

## 📦 容器架构

本 Docker 镜像将 **Frontend** 和 **Backend** 打包在一个容器中：

```
┌─────────────────────────────────────────┐
│         Docker Container                │
│                                         │
│  ┌──────────────────────────────────┐  │
│  │        Nginx (Port 8080)         │  │
│  │  - Serve Frontend Static Files   │  │
│  │  - Proxy /api to Backend         │  │
│  └──────────────────────────────────┘  │
│                  ↓                      │
│  ┌──────────────────────────────────┐  │
│  │   FastAPI Backend (Port 8000)    │  │
│  │  - OCR Recognition Service       │  │
│  │  - Image Understanding           │  │
│  │  - Object Detection              │  │
│  └──────────────────────────────────┘  │
│                                         │
│  Managed by Supervisor                  │
└─────────────────────────────────────────┘
```

## 🚀 快速开始

### 方式 1: 使用 docker-compose (推荐)

```bash
# 构建并启动
cd /home/ubuntu/ocr/code
docker-compose up -d

# 查看日志
docker-compose logs -f

# 停止
docker-compose down
```

### 方式 2: 使用便捷脚本

```bash
cd /home/ubuntu/ocr/code

# 1. 构建镜像
./docker/build.sh

# 2. 运行容器
./docker/run.sh

# 3. 查看日志
docker logs -f deepseek-ocr-app

# 4. 停止容器
./docker/stop.sh

# 5. 清理资源（可选）
./docker/clean.sh
```

### 方式 3: 使用原生 Docker 命令

```bash
cd /home/ubuntu/ocr/code

# 构建镜像
docker build -t deepseek-ocr:latest .

# 运行容器
docker run -d \
  --name deepseek-ocr-app \
  -p 8080:8080 \
  -p 8000:8000 \
  -v $(pwd)/backend/storage:/app/storage \
  -v $(pwd)/backend/logs:/app/logs \
  -v $(pwd)/backend/models:/app/models \
  -v $(pwd)/backend/ocr.db:/app/ocr.db \
  -e USE_MOCK_OCR=False \
  deepseek-ocr:latest
```

## 📝 脚本说明

### build.sh - 构建镜像

```bash
# 基本构建
./docker/build.sh

# 无缓存构建
./docker/build.sh --no-cache

# 自定义标签
./docker/build.sh --tag v1.0.0
```

### run.sh - 运行容器

```bash
# 后台运行（默认）
./docker/run.sh

# 前台运行（查看实时日志）
./docker/run.sh --foreground

# 自定义端口
./docker/run.sh --port 8080
```

### stop.sh - 停止容器

```bash
./docker/stop.sh
```

### clean.sh - 清理资源

```bash
# 交互式清理（会询问确认）
./docker/clean.sh

# 可选择清理：
# - Docker 容器
# - Docker 镜像
# - 数据卷（上传文件、日志、数据库）
```

## 🔧 配置说明

### 环境变量

在 `docker-compose.yml` 中配置或通过 `-e` 参数传递：

| 变量名 | 说明 | 默认值 |
|--------|------|--------|
| `DEBUG` | 调试模式 | `False` |
| `USE_MOCK_OCR` | 使用模拟OCR | `False` |
| `MODEL_NAME` | 模型名称 | `deepseek-ai/DeepSeek-OCR` |
| `MODEL_CACHE_DIR` | 模型缓存目录 | `/app/models` |
| `CUDA_VISIBLE_DEVICES` | GPU设备 | `0` |
| `UPLOAD_DIR` | 上传目录 | `/app/storage/uploads` |

### 数据卷（Volumes）

| 主机路径 | 容器路径 | 说明 |
|----------|----------|------|
| `./backend/storage` | `/app/storage` | 上传文件存储 |
| `./backend/logs` | `/app/logs` | 应用日志 |
| `./backend/models` | `/app/models` | OCR模型缓存 |
| `./backend/ocr.db` | `/app/ocr.db` | SQLite数据库 |

### 端口映射

| 主机端口 | 容器端口 | 说明 |
|----------|----------|------|
| `8080` | `8080` | Nginx (前端 + API代理) |
| `8000` | `8000` | FastAPI 后端（可选，直接访问） |

## 📊 访问应用

容器启动后，可以通过以下地址访问：

- **前端应用**: http://localhost:8080
- **API接口**: http://localhost:8080/api
- **API文档**: http://localhost:8080/api/docs
- **健康检查**: http://localhost:8080/api/v1/health

## 🔍 监控和调试

### 查看日志

```bash
# 查看容器日志
docker logs deepseek-ocr-app

# 实时跟踪日志
docker logs -f deepseek-ocr-app

# 查看最近100行
docker logs --tail 100 deepseek-ocr-app
```

### 进入容器

```bash
# 进入容器Shell
docker exec -it deepseek-ocr-app /bin/bash

# 容器内日志位置
cd /app/logs
ls -la

# 查看后端日志
tail -f /app/logs/backend.out.log
tail -f /app/logs/backend.err.log

# 查看Nginx日志
tail -f /var/log/nginx/access.log
tail -f /var/log/nginx/error.log
```

### 健康检查

```bash
# 检查容器状态
docker ps -a | grep deepseek-ocr

# 测试健康端点
curl http://localhost:8080/api/v1/health

# 查看容器健康状态
docker inspect deepseek-ocr-app | grep -A 10 Health
```

## 🎯 GPU 支持

如果需要使用 GPU 加速（推荐用于生产环境）：

### 1. 安装 NVIDIA Container Toolkit

```bash
# Ubuntu/Debian
distribution=$(. /etc/os-release;echo $ID$VERSION_ID)
curl -s -L https://nvidia.github.io/nvidia-docker/gpgkey | sudo apt-key add -
curl -s -L https://nvidia.github.io/nvidia-docker/$distribution/nvidia-docker.list | \
  sudo tee /etc/apt/sources.list.d/nvidia-docker.list

sudo apt-get update
sudo apt-get install -y nvidia-container-toolkit
sudo systemctl restart docker
```

### 2. 启用 GPU 支持

在 `docker-compose.yml` 中取消注释 GPU 配置：

```yaml
deploy:
  resources:
    reservations:
      devices:
        - driver: nvidia
          count: 1
          capabilities: [gpu]
```

或使用 docker run 命令：

```bash
docker run -d \
  --name deepseek-ocr-app \
  --gpus all \
  -p 8080:8080 \
  -v $(pwd)/backend/storage:/app/storage \
  -v $(pwd)/backend/models:/app/models \
  deepseek-ocr:latest
```

## 📦 预下载模型

为了加快容器启动速度，建议预先下载 DeepSeek-OCR 模型：

```bash
# 方式1: 在主机下载（推荐）
cd /home/ubuntu/ocr/code/backend
python test_download.py

# 方式2: 让容器首次运行时自动下载
# 模型会自动缓存到 ./backend/models 目录
```

## 🐛 故障排查

### 容器无法启动

```bash
# 查看容器日志
docker logs deepseek-ocr-app

# 检查端口占用
sudo lsof -i :8080
sudo lsof -i :8000

# 清理并重新构建
./docker/clean.sh
./docker/build.sh --no-cache
./docker/run.sh
```

### 无法访问前端

```bash
# 检查nginx状态
docker exec deepseek-ocr-app supervisorctl status nginx

# 重启nginx
docker exec deepseek-ocr-app supervisorctl restart nginx

# 查看nginx日志
docker exec deepseek-ocr-app tail -f /var/log/nginx/error.log
```

### API请求失败

```bash
# 检查后端状态
docker exec deepseek-ocr-app supervisorctl status backend

# 重启后端
docker exec deepseek-ocr-app supervisorctl restart backend

# 查看后端日志
docker exec deepseek-ocr-app tail -f /app/logs/backend.err.log
```

### 模型加载失败

```bash
# 检查模型目录
docker exec deepseek-ocr-app ls -la /app/models

# 查看环境变量
docker exec deepseek-ocr-app env | grep MODEL

# 启用Mock模式测试
docker stop deepseek-ocr-app
docker rm deepseek-ocr-app
docker run -d \
  --name deepseek-ocr-app \
  -p 8080:8080 \
  -e USE_MOCK_OCR=True \
  deepseek-ocr:latest
```

## 🔒 生产环境建议

### 1. 使用 HTTPS

```bash
# 使用反向代理（如 Traefik, Nginx）
# 或配置Let's Encrypt证书
```

### 2. 限制资源使用

在 `docker-compose.yml` 中添加：

```yaml
deploy:
  resources:
    limits:
      cpus: '4'
      memory: 8G
    reservations:
      cpus: '2'
      memory: 4G
```

### 3. 持久化数据

确保重要数据使用数据卷：
- 上传的文件
- 数据库文件
- 模型缓存

### 4. 监控和日志

```bash
# 配置日志轮转
# 集成监控系统（Prometheus, Grafana）
# 配置告警
```

### 5. 备份策略

```bash
# 定期备份数据库
cp backend/ocr.db backend/ocr.db.backup.$(date +%Y%m%d)

# 备份上传文件
tar -czf storage-backup-$(date +%Y%m%d).tar.gz backend/storage/
```

## 📚 更多信息

- 项目文档: [README.md](./README.md)
- 快速开始: [QUICKSTART.md](./QUICKSTART.md)
- 后端文档: [backend/README.md](./backend/README.md)

## 🤝 反馈和支持

如有问题，请查看日志文件或联系技术支持。
