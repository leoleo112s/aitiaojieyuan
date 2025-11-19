# 政务文档模板处理系统

一个智能化的政务文档模板处理系统，可以自动分析Word文档中的潜在占位符位置，并支持通过JSON数据自动填充，完美保留红头文件、页眉页脚等格式。

## 功能特点

### 核心功能

1. **模板智能分析**
   - 自动识别文档中需要替换的内容
   - 智能提示占位符位置
   - 支持多种模式匹配（下划线填空、空括号、标签后空白等）
   - 置信度评分系统

2. **占位符管理**
   - 自动提取文档中的占位符
   - 支持占位符的增删改查
   - 字段类型推断（字符串、数字、日期等）
   - 数据验证功能

3. **文档生成**
   - 完美保留原始格式（字体、颜色、对齐方式等）
   - 保留红头文件格式
   - 保留页眉页脚
   - 支持表格内容填充
   - 批量生成文档

4. **数据导入**
   - 手动填写表单
   - JSON文件导入
   - API接口导入
   - 批量数据处理

### 占位符语法

系统使用 `{{placeholder}}` 语法，例如：
- `{{name}}` - 姓名
- `{{gender}}` - 性别
- `{{identity_no}}` - 证件号码
- `{{content}}` - 内容描述

## 技术栈

### 后端
- **框架**: FastAPI 0.104+
- **文档处理**: python-docx 1.1.0
- **数据验证**: Pydantic 2.5+
- **服务器**: Uvicorn

### 前端
- **框架**: Vue 3.3+
- **构建工具**: Vite 5.0+
- **UI组件**: Ant Design Vue 4.0+
- **状态管理**: Pinia 2.1+
- **HTTP客户端**: Axios 1.6+

### 部署
- **容器化**: Docker + Docker Compose
- **Web服务器**: Nginx (前端)
- **Python服务器**: Uvicorn (后端)

## 项目结构

```
aitiaojieyuan/
├── backend/                 # 后端代码
│   ├── api/                 # API路由
│   │   ├── templates.py     # 模板管理接口
│   │   └── documents.py     # 文档生成接口
│   ├── services/            # 业务逻辑
│   │   ├── template_analyzer.py      # 模板分析服务
│   │   ├── placeholder_manager.py    # 占位符管理服务
│   │   └── document_generator.py     # 文档生成服务
│   ├── models/              # 数据模型
│   │   ├── template.py      # 模板模型
│   │   └── document.py      # 文档模型
│   ├── config.py            # 配置文件
│   └── main.py              # 主应用
├── frontend/                # 前端代码
│   ├── src/
│   │   ├── views/           # 页面组件
│   │   │   ├── TemplateManagement.vue  # 模板管理页面
│   │   │   └── DocumentGenerate.vue    # 文档生成页面
│   │   ├── api/             # API调用
│   │   ├── router/          # 路由配置
│   │   └── main.js          # 入口文件
│   ├── package.json
│   └── vite.config.js
├── templates/               # 模板存储目录
├── uploads/                 # 用户上传目录
├── outputs/                 # 生成文档目录
├── requirements.txt         # Python依赖
├── docker-compose.yml       # Docker编排
├── Dockerfile.backend       # 后端Docker配置
├── Dockerfile.frontend      # 前端Docker配置
└── README.md                # 项目文档
```

## 快速开始

### 方式一：Docker部署（推荐）

1. **克隆项目**
```bash
git clone <repository-url>
cd aitiaojieyuan
```

2. **启动服务**
```bash
docker-compose up -d
```

3. **访问应用**
- 前端界面: http://localhost
- API文档: http://localhost:8000/docs

### 方式二：本地开发

#### 后端启动

1. **创建虚拟环境**
```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
# 或
venv\Scripts\activate  # Windows
```

2. **安装依赖**
```bash
pip install -r requirements.txt
```

3. **启动后端服务**
```bash
cd backend
python main.py
```

后端服务将在 http://localhost:8000 启动

#### 前端启动

1. **安装依赖**
```bash
cd frontend
npm install
```

2. **启动开发服务器**
```bash
npm run dev
```

前端服务将在 http://localhost:5173 启动

## 使用指南

### 1. 上传模板

1. 进入"模板管理"页面
2. 点击"上传模板"按钮
3. 选择.docx格式的Word文档
4. 填写模板名称、描述和分类
5. 点击确定上传

### 2. 分析模板

1. 在模板列表中找到目标模板
2. 点击"分析占位符"按钮
3. 系统会自动识别文档中潜在的占位符位置
4. 查看分析结果，包括置信度和建议的占位符名称

### 3. 生成文档

#### 手动填写

1. 进入"文档生成"页面
2. 选择要使用的模板
3. 在表单中填写各字段的值
4. 点击"预览"查看替换效果
5. 点击"生成文档"
6. 下载生成的文档

#### JSON导入

1. 准备JSON数据文件，例如：
```json
{
  "name": "张三",
  "gender": "男",
  "identity_no": "110101199001011234",
  "number_of_visitors": "1",
  "address": "北京市东城区XX街道",
  "residential_address": "北京市朝阳区YY小区",
  "contact_number": "13800138000",
  "content": "反映小区物业管理问题"
}
```

2. 在"文档生成"页面选择"导入JSON"标签
3. 上传JSON文件或直接粘贴JSON内容
4. 点击"解析JSON"
5. 生成文档

### 4. API调用

#### 上传模板

```bash
curl -X POST "http://localhost:8000/api/templates/upload" \
  -H "Content-Type: multipart/form-data" \
  -F "file=@template.docx" \
  -F "name=我的模板" \
  -F "description=模板描述"
```

#### 生成文档

```bash
curl -X POST "http://localhost:8000/api/documents/generate" \
  -H "Content-Type: application/json" \
  -d '{
    "template_id": "template_xxxxx",
    "data": {
      "name": "张三",
      "gender": "男",
      "identity_no": "110101199001011234"
    }
  }'
```

## API文档

启动后端服务后，访问 http://localhost:8000/docs 查看完整的API文档。

### 主要接口

#### 模板管理
- `POST /api/templates/upload` - 上传模板
- `GET /api/templates/list` - 获取模板列表
- `GET /api/templates/{template_id}` - 获取模板详情
- `POST /api/templates/{template_id}/analyze` - 分析模板
- `DELETE /api/templates/{template_id}` - 删除模板

#### 文档生成
- `POST /api/documents/generate` - 生成文档
- `POST /api/documents/generate-batch` - 批量生成
- `POST /api/documents/preview` - 预览文档
- `POST /api/documents/import-json` - 导入JSON数据
- `GET /api/documents/download/{filename}` - 下载文档

## 配置说明

### 环境变量

创建 `.env` 文件（参考 `.env.example`）：

```env
# 应用配置
APP_NAME=政务文档模板处理系统
DEBUG=True

# 服务器配置
HOST=0.0.0.0
PORT=8000

# 文件大小限制（MB）
MAX_UPLOAD_SIZE=10
```

### 占位符配置

在 `backend/config.py` 中可以修改占位符语法：

```python
PLACEHOLDER_START = "{{"
PLACEHOLDER_END = "}}"
```

## 部署到生产环境

### 云服务器部署

1. **安装Docker和Docker Compose**
```bash
# 安装Docker
curl -fsSL https://get.docker.com -o get-docker.sh
sh get-docker.sh

# 安装Docker Compose
sudo curl -L "https://github.com/docker/compose/releases/download/v2.20.0/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
sudo chmod +x /usr/local/bin/docker-compose
```

2. **克隆项目**
```bash
git clone <repository-url>
cd aitiaojieyuan
```

3. **配置环境变量**
```bash
cp .env.example .env
# 编辑.env文件，设置DEBUG=False
```

4. **启动服务**
```bash
docker-compose up -d
```

5. **配置Nginx反向代理（可选）**

如果需要使用域名和HTTPS，可以配置Nginx：

```nginx
server {
    listen 80;
    server_name your-domain.com;

    location / {
        proxy_pass http://localhost:80;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

## 常见问题

### 1. 为什么生成的文档格式有变化？

系统使用python-docx库，会尽最大努力保留原始格式。但某些复杂格式可能需要调整。建议：
- 使用简单的格式
- 避免过度使用样式
- 在占位符周围使用统一的格式

### 2. 如何批量生成文档？

准备JSON数组格式的数据，使用批量生成接口：
```json
[
  {"name": "张三", "gender": "男"},
  {"name": "李四", "gender": "女"}
]
```

### 3. 支持哪些文档格式？

目前仅支持.docx格式（Word 2007及以上版本）。不支持.doc格式。

## 开发指南

### 添加新的占位符模式

在 `backend/services/template_analyzer.py` 中的 `patterns` 列表添加：

```python
self.patterns = [
    # 新模式
    (r"正则表达式", "描述", 置信度),
    # ...
]
```

### 自定义字段映射

在 `backend/services/placeholder_manager.py` 中修改 `field_mappings`：

```python
self.field_mappings = {
    "中文字段名": "英文占位符名",
    # ...
}
```

## 贡献指南

欢迎提交Issue和Pull Request！

## 许可证

MIT License

## 联系方式

如有问题，请提交Issue或联系开发团队。
