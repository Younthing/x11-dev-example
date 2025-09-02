#!/usr/bin/env python3
"""
启动脚本，用于通过 uv run 运行示例应用
"""

if __name__ == "__main__":
    from src.example_app import *
    
    app = QApplication(sys.argv)
    window = DemoWindow()
    window.show()
    sys.exit(app.exec())