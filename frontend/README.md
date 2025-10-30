# DeepSeek-OCR Frontend

React + TypeScript 前端应用。

## 功能特性

- ✅ 文件上传
- ✅ OCR 识别
- ✅ 实时进度显示
- ✅ 结果展示
- ✅ 响应式设计

## 技术栈

- **React 18** - UI 框架
- **TypeScript** - 类型安全
- **Vite** - 构建工具
- **Axios** - HTTP 客户端

## 快速开始

### 1. 安装依赖

```bash
cd /home/ubuntu/ocr/code/frontend

npm install
# 或
pnpm install
```

### 2. 启动开发服务器

```bash
npm run dev
```

访问 http://localhost:3000

### 3. 构建生产版本

```bash
npm run build
```

构建产物在 `dist/` 目录。

## 项目结构

```
frontend/
├── src/
│   ├── components/          # React 组件
│   │   ├── FileUpload.tsx   # 文件上传组件
│   │   └── OCRResult.tsx    # 结果展示组件
│   ├── services/            # API 服务
│   │   └── api.ts           # API 调用封装
│   ├── App.tsx              # 主应用组件
│   ├── App.css              # 应用样式
│   ├── main.tsx             # 入口文件
│   └── index.css            # 全局样式
├── public/                  # 静态资源
├── index.html               # HTML 模板
├── package.json             # 依赖配置
├── tsconfig.json            # TypeScript 配置
└── vite.config.ts           # Vite 配置
```

## 使用说明

1. **上传图片**：点击"Upload & Recognize"按钮选择图片
2. **等待识别**：系统会自动上传并开始 OCR 识别
3. **查看结果**：识别完成后自动显示结果

## 开发说明

### API 配置

API 基础 URL 配置在 `src/services/api.ts`:

```typescript
const API_BASE_URL = 'http://localhost:8000/api/v1'
```

### 添加新组件

```typescript
// src/components/MyComponent.tsx
function MyComponent() {
  return <div>Hello</div>
}

export default MyComponent
```

### 调用 API

```typescript
import { uploadFile } from '../services/api'

const result = await uploadFile(file)
```

## 环境要求

- Node.js >= 18
- npm >= 9 或 pnpm >= 8

## License

MIT
