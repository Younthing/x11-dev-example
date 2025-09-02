# PySide6 Docker Development Environment

一个完整的 PySide6 开发环境，支持在浏览器中通过 noVNC 查看和交互 GUI 应用。

## 特性

- 🐳 基于 Docker 的隔离开发环境
- 🖥️ 通过 noVNC 在浏览器中显示 GUI
- 🚀 使用 uv 进行快速 Python 包管理
- 🔧 完整的 VSCode Remote 支持
- 🎨 支持中文字体和国际化

## 快速开始

### 1. 构建容器

```bash
docker-compose build
```

### 2. 启动环境

```bash
docker-compose up -d
```

### 查看状态

```bash
docker exec pyside6-dev-env supervisorctl status
```

### 3. 访问 noVNC

打开浏览器访问：<http://localhost:6080>

### 4. 开发模式

#### 使用 VSCode Remote

1. 安装 Remote - Containers 扩展
2. 在 VSCode 中打开项目文件夹
3. 选择 "Reopen in Container"

#### 直接在容器中开发

```bash
# 进入容器
docker exec -it pyside6-dev-env bash

# 运行示例应用
uv run run_app.py

# 或直接运行源文件
uv run src/example_app.py
```

## 项目结构

```
.
├── src/                    # 源代码
│   └── example_app.py     # 示例 PySide6 应用
├── docker/                # Docker 配置
│   ├── Dockerfile         # Docker 镜像定义
│   ├── supervisord.conf   # Supervisor 配置
│   └── start-novnc.sh     # 启动脚本
├── .devcontainer/         # VSCode Remote 配置
├── .vscode/              # VSCode 调试配置
├── pyproject.toml        # uv 项目配置
├── docker-compose.yml    # Docker Compose 配置
└── run_app.py           # 应用启动脚本
```

## 开发工作流

1. 编辑代码（本地 VSCode 或容器内）
2. 使用 `uv run` 运行应用
3. 在浏览器 noVNC 界面中查看结果
4. 使用 VSCode 调试功能进行调试

## 常用命令

```bash
# 安装新依赖
uv add package_name

# 运行测试
uv run pytest

# 代码格式化
uv run black .

# 代码检查
uv run pylint src/

# 启动 Jupyter
uv run jupyter lab --ip=0.0.0.0 --port=8888 --allow-root --no-browser
```

## 端口说明

- 6080: noVNC Web 界面
- 5900: VNC 服务端口
- 8888: Jupyter Lab (可选)

## 故障排除

### GUI 应用无法显示

检查容器内环境变量：

```bash
echo $DISPLAY  # 应该显示 :0
```

### 中文字体问题

```bash
# 检查字体安装
fc-list | grep -i chinese

# 刷新字体缓存
fc-cache -fv
```

### 服务状态检查

```bash
# 检查所有服务状态
supervisorctl status

# 重启服务
supervisorctl restart all
```
