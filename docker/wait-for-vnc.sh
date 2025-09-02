#!/bin/sh
HOST=localhost
PORT=5900
echo "Waiting for VNC server at $HOST:$PORT..."
while ! nc -z -w1 $HOST $PORT; do
  sleep 1
done
echo "VNC server is up! Starting websockify..."
exec websockify --web=/usr/share/novnc/ 6080 $HOST:$PORT