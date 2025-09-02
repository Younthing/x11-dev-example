#!/bin/bash

echo "Starting noVNC environment..."

# 创建日志目录
mkdir -p /var/log/supervisor

# 启动supervisor
exec /usr/bin/supervisord -c /etc/supervisor/conf.d/supervisord.conf