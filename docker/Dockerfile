FROM ghcr.io/astral-sh/uv:debian

# 设置环境变量
ENV DEBIAN_FRONTEND=noninteractive
ENV DISPLAY=:0
ENV PYTHONUNBUFFERED=1

# 配置清华源
RUN echo "deb https://mirrors.tuna.tsinghua.edu.cn/debian/ bookworm main contrib non-free non-free-firmware" > /etc/apt/sources.list && \
    echo "deb https://mirrors.tuna.tsinghua.edu.cn/debian/ bookworm-updates main contrib non-free non-free-firmware" >> /etc/apt/sources.list && \
    echo "deb https://mirrors.tuna.tsinghua.edu.cn/debian/ bookworm-backports main contrib non-free non-free-firmware" >> /etc/apt/sources.list && \
    echo "deb https://mirrors.tuna.tsinghua.edu.cn/debian-security bookworm-security main contrib non-free non-free-firmware" >> /etc/apt/sources.list

# 更新软件源并安装所有依赖（一次性安装，减少层数）
# 更新軟體源並安裝所有依賴（一次性安裝，減少層數）
RUN apt-get update && apt-get install -y --no-install-recommends \
    # 1. 基礎與開發工具
    # build-essential 和 git 在開發環境中有用，但在純執行環境中可移除
    build-essential \
    ca-certificates \
    curl \
    git \
    htop \
    locales \
    net-tools \
    procps \
    sudo \
    vim \
    wget \

    # 2. GUI 環境核心 (X11, VNC, Supervisor)
    fluxbox \
    novnc \
    supervisor \
    websockify \
    x11vnc \
    xvfb \
    netcat-openbsd \

    # 3. PySide6 / Qt 執行時核心依賴
    # 包含了我們在偵錯過程中發現的所有必要函式庫
    libegl1-mesa \
    libgl1-mesa-glx \
    libglib2.0-0 \
    libgomp1 \
    libsm6 \
    libxext6 \
    libxrender1 \
    libdbus-1-3 \
    libts0 \
    libxcb-xinerama0 \
    libxcomposite1 \

    # 4. XCB 相關插件依賴 (非常重要)
    libxcb-cursor0 \
    libxcb-icccm4 \
    libxcb-image0 \
    libxcb-keysyms1 \
    libxcb-randr0 \
    libxcb-render-util0 \
    libxcb-shape0 \
    libxcb-xfixes0 \
    libxcb-xkb1 \
    libxkbcommon-x11-0 \

    # 5. 字體與中文化支援
    fontconfig \
    fonts-liberation \
    fonts-noto \
    fonts-noto-cjk \
    fonts-wqy-microhei \
    fonts-wqy-zenhei \

    # 6. 可選的多媒體支援 (如果您的應用需要播放音影片)
    # 預設註解掉，如果需要再開啟
    # libasound2 \
    # libpulse0 \
    # libgstreamer1.0-0 \
    # libgstreamer-plugins-base1.0-0 \
    # gstreamer1.0-plugins-base \
    # gstreamer1.0-plugins-good \
    # gstreamer1.0-alsa \

    # 清理apt快取
    && rm -rf /var/lib/apt/lists/* \
    && apt-get clean

# 克隆noVNC和websockify
RUN ln -sf /usr/share/novnc/vnc.html /usr/share/novnc/index.html 

COPY docker/wait-for-vnc.sh /usr/local/bin/wait-for-vnc.sh
COPY docker/supervisord.conf /etc/supervisor/conf.d/supervisord.conf
COPY docker/start-novnc.sh /usr/local/bin/start-novnc.sh
RUN chmod +x /usr/local/bin/start-novnc.sh && \
    chmod +x /usr/local/bin/wait-for-vnc.sh
    
# 创建工作目录
WORKDIR /workspace

# 暴露端口
EXPOSE 6080 5900 8888

# 默认命令
CMD ["/usr/local/bin/start-novnc.sh"]