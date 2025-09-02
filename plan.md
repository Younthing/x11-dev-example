# VSCode Remote + noVNC 开发PySide6应用完整教程

## 项目结构

```
your-project/
├── .devcontainer/
│   └── devcontainer.json
├── docker/
│   ├── Dockerfile
│   ├── supervisord.conf
│   └── start-novnc.sh
├── src/
│   └── your_app.py          # 您现有的PySide6代码
├── docker-compose.yml
└── README.md
```

## Step 1: 创建Dockerfile

创建 `docker/Dockerfile`：

```dockerfile
FROM python:3.11-slim

# 设置环境变量
ENV DEBIAN_FRONTEND=noninteractive
ENV DISPLAY=:0
ENV PYTHONUNBUFFERED=1

# 安装系统依赖
RUN apt-get update && apt-get install -y \
    # X11虚拟显示
    xvfb \
    x11vnc \
    fluxbox \
    # noVNC依赖
    git \
    net-tools \
    novnc \
    websockify \
    supervisor \
    # PySide6/Qt依赖
    libgl1-mesa-glx \
    libglib2.0-0 \
    libsm6 \
    libxext6 \
    libxrender1 \
    libgomp1 \
    libxkbcommon-x11-0 \
    libxcb-icccm4 \
    libxcb-image0 \
    libxcb-keysyms1 \
    libxcb-randr0 \
    libxcb-render-util0 \
    libxcb-xinerama0 \
    libxcb-xfixes0 \
    libdbus-1-3 \
    # 字体支持
    fonts-liberation \
    fonts-noto \
    fonts-noto-cjk \
    fonts-noto-cjk-extra \
    fonts-noto-color-emoji \
    fonts-wqy-microhei \
    fonts-wqy-zenhei \
    fontconfig \
    locales \
    # 开发工具
    build-essential \
    curl \
    vim \
    sudo \
    && rm -rf /var/lib/apt/lists/*

# 克隆noVNC (如果系统包不可用)
RUN if [ ! -d /usr/share/novnc ]; then \
        git clone https://github.com/novnc/noVNC.git /usr/share/novnc && \
        git clone https://github.com/novnc/websockify.git /usr/share/novnc/utils/websockify; \
    fi

# 配置locale和字体
RUN locale-gen en_US.UTF-8 zh_CN.UTF-8 && \
    update-locale LANG=en_US.UTF-8 && \
    fc-cache -fv

# 设置环境变量支持中文
ENV LANG=en_US.UTF-8
ENV LANGUAGE=en_US:en
ENV LC_ALL=en_US.UTF-8

# 创建noVNC的index页面软链接
RUN ln -sf /usr/share/novnc/vnc.html /usr/share/novnc/index.html

# 安装Python包
RUN pip install --no-cache-dir \
    PySide6 \
    numpy \
    pandas \
    matplotlib \
    # 开发工具
    ipython \
    jupyter \
    black \
    pylint \
    pytest \
    debugpy

# 复制配置文件
COPY supervisord.conf /etc/supervisor/conf.d/supervisord.conf
COPY start-novnc.sh /usr/local/bin/start-novnc.sh
RUN chmod +x /usr/local/bin/start-novnc.sh

# 创建工作目录
WORKDIR /workspace

# 暴露端口
EXPOSE 6080 5900 8888

# 默认命令
CMD ["/usr/local/bin/start-novnc.sh"]
```

## Step 2: 创建Supervisor配置

创建 `docker/supervisord.conf`：

```ini
[supervisord]
nodaemon=true
user=root
logfile=/var/log/supervisor/supervisord.log
pidfile=/var/run/supervisord.pid

[program:xvfb]
priority=10
command=Xvfb :0 -screen 0 1920x1080x24 +extension GLX +render -noreset
autorestart=true
stdout_logfile=/var/log/supervisor/xvfb.log
stderr_logfile=/var/log/supervisor/xvfb.err
environment=DISPLAY=":0"

[program:fluxbox]
priority=15
command=fluxbox
autorestart=true
stdout_logfile=/var/log/supervisor/fluxbox.log
stderr_logfile=/var/log/supervisor/fluxbox.err
environment=DISPLAY=":0",HOME="/root"
# 注意：supervisord不支持depends_on，需要用priority控制启动顺序

[program:x11vnc]
priority=20
command=x11vnc -display :0 -forever -shared -nopw -xkb -noxrecord -noxfixes -noxdamage -nodpms
autorestart=true
stdout_logfile=/var/log/supervisor/x11vnc.log
stderr_logfile=/var/log/supervisor/x11vnc.err
startsecs=2

[program:novnc]
priority=25
command=websockify --web=/usr/share/novnc/ 6080 localhost:5900
autorestart=true
stdout_logfile=/var/log/supervisor/novnc.log
stderr_logfile=/var/log/supervisor/novnc.err
startsecs=3

[group:gui]
programs=xvfb,fluxbox,x11vnc,novnc
```

## Step 3: 创建启动脚本

创建 `docker/start-novnc.sh`：

```bash
#!/bin/bash

echo "Starting noVNC environment..."

# 创建日志目录
mkdir -p /var/log/supervisor

# 启动supervisor
exec /usr/bin/supervisord -c /etc/supervisor/conf.d/supervisord.conf
```

## Step 4: 创建docker-compose.yml

在项目根目录创建 `docker-compose.yml`：

```yaml
version: '3.8'

services:
  pyside6-dev:
    build:
      context: .
      dockerfile: docker/Dockerfile
    container_name: pyside6-dev-env
    hostname: pyside6-dev
    
    # 端口映射
    ports:
      - "6080:6080"   # noVNC web界面
      - "5900:5900"   # VNC端口（可选）
      - "8888:8888"   # Jupyter（可选）
    
    # 挂载卷
    volumes:
      - ./src:/workspace/src:cached
      - ./data:/workspace/data:cached
      - ./notebooks:/workspace/notebooks:cached
      # VSCode server
      - vscode-server:/root/.vscode-server
      - vscode-server-insiders:/root/.vscode-server-insiders
    
    # 环境变量
    environment:
      - DISPLAY=:0
      - PYTHONPATH=/workspace
      - QT_X11_NO_MITSHM=1
      - QT_DEBUG_PLUGINS=0
    
    # 资源限制（可选）
    deploy:
      resources:
        limits:
          cpus: '4'
          memory: 8G
        reservations:
          cpus: '2'
          memory: 4G
    
    # 保持容器运行
    stdin_open: true
    tty: true
    
    # 网络模式（如需要可改为host）
    # network_mode: host

volumes:
  vscode-server:
  vscode-server-insiders:
```

## Step 5: 配置VSCode Remote

创建 `.devcontainer/devcontainer.json`：

```json
{
    "name": "PySide6 Development",
    "dockerComposeFile": "../docker-compose.yml",
    "service": "pyside6-dev",
    "workspaceFolder": "/workspace",
    
    "customizations": {
        "vscode": {
            "extensions": [
                "ms-python.python",
                "ms-python.vscode-pylance",
                "ms-python.debugpy",
                "ms-toolsai.jupyter",
                "charliermarsh.ruff",
                "GitHub.copilot",
                "eamodio.gitlens",
                "usernamehw.errorlens",
                "oderwat.indent-rainbow"
            ],
            "settings": {
                "python.defaultInterpreterPath": "/usr/local/bin/python",
                "python.linting.enabled": true,
                "python.linting.pylintEnabled": true,
                "python.formatting.provider": "black",
                "python.formatting.blackPath": "/usr/local/bin/black",
                "editor.formatOnSave": true,
                "editor.rulers": [80, 120],
                "terminal.integrated.defaultProfile.linux": "bash",
                "files.watcherExclude": {
                    "**/.git/objects/**": true,
                    "**/.git/subtree-cache/**": true,
                    "**/node_modules/**": true,
                    "**/.vscode-server/**": true
                }
            }
        }
    },
    
    "forwardPorts": [6080, 5900, 8888],
    "portsAttributes": {
        "6080": {
            "label": "noVNC",
            "onAutoForward": "notify"
        },
        "5900": {
            "label": "VNC",
            "onAutoForward": "silent"
        },
        "8888": {
            "label": "Jupyter",
            "onAutoForward": "silent"
        }
    },
    
    "postCreateCommand": "pip install -e . 2>/dev/null || true",
    "remoteUser": "root"
}
```

## Step 6: 创建示例PySide6应用

创建 `src/example_app.py`（这只是示例，您可以使用自己的代码）：

```python
#!/usr/bin/env python3
"""
示例PySide6应用 - 无需任何修改即可在容器中运行
"""

import sys
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, 
    QHBoxLayout, QPushButton, QTextEdit, QLabel, QSlider
)
from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QFont
import random

class DemoWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("PySide6 in Docker - Demo App")
        self.setGeometry(100, 100, 800, 600)
        
        # 创建中心部件
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # 主布局
        main_layout = QVBoxLayout(central_widget)
        
        # 标题
        title = QLabel("🚀 PySide6 Docker Development Environment")
        title.setAlignment(Qt.AlignCenter)
        title.setFont(QFont("Arial", 16, QFont.Bold))
        main_layout.addWidget(title)
        
        # 文本编辑器
        self.text_edit = QTextEdit()
        self.text_edit.setPlaceholderText("在这里输入文本...")
        main_layout.addWidget(self.text_edit)
        
        # 滑块和标签
        slider_layout = QHBoxLayout()
        self.slider = QSlider(Qt.Horizontal)
        self.slider.setRange(0, 100)
        self.slider.setValue(50)
        self.slider_label = QLabel("50")
        self.slider.valueChanged.connect(
            lambda v: self.slider_label.setText(str(v))
        )
        slider_layout.addWidget(QLabel("值:"))
        slider_layout.addWidget(self.slider)
        slider_layout.addWidget(self.slider_label)
        main_layout.addLayout(slider_layout)
        
        # 按钮组
        button_layout = QHBoxLayout()
        
        btn_test = QPushButton("测试按钮")
        btn_test.clicked.connect(self.on_test_click)
        button_layout.addWidget(btn_test)
        
        btn_random = QPushButton("随机颜色")
        btn_random.clicked.connect(self.change_color)
        button_layout.addWidget(btn_random)
        
        btn_clear = QPushButton("清空文本")
        btn_clear.clicked.connect(self.text_edit.clear)
        button_layout.addWidget(btn_clear)
        
        main_layout.addLayout(button_layout)
        
        # 状态栏
        self.status_bar = self.statusBar()
        self.status_bar.showMessage("就绪")
        
        # 定时器示例
        self.timer = QTimer()
        self.timer.timeout.connect(self.update_status)
        self.timer.start(1000)
        
    def on_test_click(self):
        text = self.text_edit.toPlainText()
        if text:
            self.text_edit.append(f"\n✅ 你输入了: {text}")
        else:
            self.text_edit.setText("👋 Hello from Docker Container!")
    
    def change_color(self):
        colors = ['#FF6B6B', '#4ECDC4', '#45B7D1', '#96CEB4', '#FFEAA7']
        color = random.choice(colors)
        self.setStyleSheet(f"QMainWindow {{ background-color: {color}; }}")
    
    def update_status(self):
        import datetime
        now = datetime.datetime.now().strftime("%H:%M:%S")
        self.status_bar.showMessage(f"运行中... 时间: {now}")

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = DemoWindow()
    window.show()
    sys.exit(app.exec())
```

## Step 7: 启动和使用

### 7.1 构建和启动容器

```bash
# 在项目根目录执行
cd your-project/

# 构建镜像
docker-compose build

# 启动容器
docker-compose up -d

# 查看日志
docker-compose logs -f
```

### 7.2 访问noVNC界面

1. 打开浏览器，访问：`http://localhost:6080` 或 `http://远程服务器IP:6080`
2. 点击 "Connect" 连接
3. 您应该能看到一个Linux桌面环境

### 7.3 在VSCode中开发

1. **安装VSCode扩展**：
   - Remote - Containers
   - Remote Development

2. **连接到容器**：
   - 打开VSCode
   - 按 `F1` 或 `Ctrl+Shift+P`
   - 输入 "Remote-Containers: Open Folder in Container"
   - 选择您的项目文件夹

3. **开始开发**：
   - VSCode会自动连接到容器
   - 打开终端（在容器内）
   - 运行您的PySide6应用：

   ```bash
   cd /workspace/src
   python your_app.py
   ```

4. **在浏览器中查看GUI**：
   - 应用会自动在容器的虚拟显示器上运行
   - 通过 `http://localhost:6080` 查看和交互

## Step 8: 开发工作流

### 8.1 典型工作流程

```bash
# 1. 在VSCode中编辑代码
# 2. 在VSCode终端中运行
python /workspace/src/your_app.py

# 3. 在浏览器noVNC中查看效果
# 4. 使用VSCode调试功能
```

### 8.2 调试配置

在VSCode中创建 `.vscode/launch.json`：

```json
{
    "version": "0.2.0",
    "configurations": [
        {
            "name": "Python: Current File",
            "type": "python",
            "request": "launch",
            "program": "${file}",
            "console": "integratedTerminal",
            "env": {
                "DISPLAY": ":0",
                "PYTHONPATH": "/workspace"
            }
        },
        {
            "name": "Python: PySide6 App",
            "type": "python",
            "request": "launch",
            "program": "/workspace/src/your_app.py",
            "console": "integratedTerminal",
            "env": {
                "DISPLAY": ":0",
                "PYTHONPATH": "/workspace"
            }
        }
    ]
}
```

### 8.3 运行多个GUI程序

如果需要同时运行多个GUI程序：

```bash
# 终端1
python app1.py &

# 终端2  
python app2.py &

# 它们都会显示在同一个虚拟桌面上
```

## 常用命令速查

```bash
# 启动环境
docker-compose up -d

# 停止环境
docker-compose down

# 重新构建
docker-compose build --no-cache

# 进入容器shell
docker exec -it pyside6-dev-env bash

# 查看容器日志
docker-compose logs -f

# 重启VNC服务
docker exec pyside6-dev-env supervisorctl restart all

# 检查服务状态
docker exec pyside6-dev-env supervisorctl status

# 测试中文显示
docker exec pyside6-dev-env python -c "
from PySide6.QtWidgets import QApplication, QLabel
import sys
app = QApplication(sys.argv)
label = QLabel('中文测试：你好世界！🎉')
label.show()
app.exec()
"

# 查看可用字体
docker exec pyside6-dev-env fc-list :lang=zh
```

## 故障排除

### 问题1: noVNC连接不上

```bash
# 检查端口
docker-compose ps
netstat -tlnp | grep 6080

# 检查supervisor状态
docker exec pyside6-dev-env supervisorctl status
```

### 问题2: GUI程序无法启动

```bash
# 检查DISPLAY变量
docker exec pyside6-dev-env echo $DISPLAY

# 测试X11
docker exec pyside6-dev-env xeyes  # 应该能看到眼睛图标
```

### 问题3: 中文显示问题

```bash
# 检查字体安装
docker exec pyside6-dev-env fc-list | grep -i chinese
docker exec pyside6-dev-env fc-list | grep -i noto

# 刷新字体缓存
docker exec pyside6-dev-env fc-cache -fv

# 设置Qt字体（在Python代码中）
from PySide6.QtGui import QFont
app.setFont(QFont("Noto Sans CJK SC", 10))
```

### 问题4: 性能优化

```bash
# 降低分辨率（修改supervisord.conf）
command=Xvfb :0 -screen 0 1280x720x24

# 增加容器资源（修改docker-compose.yml）
```

## 高级技巧

### 1. 自动启动应用

在 `supervisord.conf` 添加：

```ini
[program:myapp]
command=python /workspace/src/your_app.py
autorestart=false
environment=DISPLAY=":0"
startsecs=10
priority=100
```

### 2. 使用Jupyter开发

```bash
# 在容器内启动Jupyter
jupyter lab --ip=0.0.0.0 --port=8888 --allow-root --no-browser

# 访问 http://localhost:8888
```

### 3. 录制操作视频

```bash
# 安装录制工具
apt-get install -y ffmpeg

# 录制
ffmpeg -video_size 1920x1080 -framerate 25 -f x11grab -i :0 output.mp4
```

## 总结

这个设置的优势：

- ✅ **无需修改代码** - 您的PySide6代码完全不用改
- ✅ **开发体验好** - VSCode全功能支持
- ✅ **易于访问** - 只需浏览器
- ✅ **可以团队共享** - 其他人也能通过浏览器查看
- ✅ **支持调试** - 完整的断点调试功能
- ✅ **隔离环境** - 不污染主机系统
