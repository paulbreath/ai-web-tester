#!/usr/bin/env python3
"""
AI网页测试工具启动脚本
"""

import os
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

if not os.getenv('OPENAI_API_KEY'):
    print("⚠️  警告: OPENAI_API_KEY 未设置，AI分析功能将不可用")
    print("   请在 .env 文件中设置 OPENAI_API_KEY")
    print()

from app import app

if __name__ == '__main__':
    port = int(os.getenv('PORT', 5000))
    debug = os.getenv('FLASK_DEBUG', 'True').lower() == 'true'

    print(f"""
    🚀 AI网页测试工具启动中...
    
    📍 访问地址: http://localhost:{port}
    📁 配置文件: {'✓ 已加载' if os.path.exists('.env') else '✗ 未找到'}
    🤖 AI功能: {'✓ 可用' if os.getenv('OPENAI_API_KEY') else '✗ 不可用'}
    🔧 调试模式: {'✓ 开启' if debug else '✗ 关闭'}
    
    按 Ctrl+C 停止服务
    """)

    app.run(host='0.0.0.0', port=port, debug=debug)
