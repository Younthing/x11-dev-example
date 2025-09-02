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