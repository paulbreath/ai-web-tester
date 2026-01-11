"""
AI网页测试工具 - Flask后端应用
提供REST API和Web界面
"""

from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
from tester import run_ai_tests, generate_ai_report
import os
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

app = Flask(__name__, static_folder='static', template_folder='templates')
CORS(app)

# 配置
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'dev-key-123')
app.config['JSON_AS_ASCII'] = False  # 支持中文JSON

# 测试历史记录（生产环境应使用数据库）
test_history = []


@app.route('/', methods=['GET'])
def index():
    """主页面"""
    return render_template('index.html')


@app.route('/api/test', methods=['POST'])
def test_product():
    """单个URL测试接口"""
    try:
        data = request.json
        if not data:
            return jsonify({"error": "未提供JSON数据"}), 400

        url = data.get('url')
        if not url:
            return jsonify({"error": "URL是必需的"}), 400

        # 确保URL有协议前缀
        if not url.startswith(('http://', 'https://')):
            url = 'https://' + url

        # 获取测试场景
        scenarios = data.get('scenarios', [
            "loading", "functionality", "usability",
            "performance", "accessibility", "security"
        ])

        # 运行测试
        print(f"开始测试URL: {url}")
        test_results = run_ai_tests(url, scenarios)

        # 生成报告
        report_format = data.get('format', 'json')
        report = generate_ai_report(test_results, format=report_format)

        # 保存到历史记录
        test_entry = {
            "id": len(test_history) + 1,
            "url": url,
            "timestamp": test_results.get("page_info", {}).get("timestamp"),
            "results": report,
            "status": "completed" if "error" not in test_results else "failed"
        }
        test_history.append(test_entry)

        return jsonify(report)

    except Exception as e:
        print(f"测试错误: {e}")
        return jsonify({
            "error": str(e),
            "message": "测试过程中出现错误，请检查URL或稍后重试"
        }), 500


@app.route('/api/test/batch', methods=['POST'])
def batch_test():
    """批量URL测试接口"""
    try:
        data = request.json
        urls = data.get('urls', [])

        if not urls:
            return jsonify({"error": "未提供URL列表"}), 400

        if len(urls) > 10:
            return jsonify({"error": "批量测试最多支持10个URL"}), 400

        results = []
        for url in urls:
            try:
                # 确保URL有协议前缀
                if not url.startswith(('http://', 'https://')):
                    url = 'https://' + url

                print(f"批量测试: {url}")
                test_results = run_ai_tests(url)
                report = generate_ai_report(test_results)
                
                results.append({
                    "url": url,
                    "status": "success",
                    "report": report
                })
            except Exception as e:
                print(f"批量测试错误 ({url}): {e}")
                results.append({
                    "url": url,
                    "status": "error",
                    "error": str(e)
                })

        return jsonify({"results": results, "total": len(urls), "success": sum(1 for r in results if r["status"] == "success")})

    except Exception as e:
        print(f"批量测试错误: {e}")
        return jsonify({"error": str(e)}), 500


@app.route('/api/history', methods=['GET'])
def get_history():
    """获取测试历史记录"""
    try:
        limit = int(request.args.get('limit', 20))
        return jsonify({
            "total": len(test_history),
            "history": test_history[-limit:][::-1]  # 最新的在前
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/api/config', methods=['GET'])
def get_config():
    """获取系统配置"""
    return jsonify({
        "ai_enabled": bool(os.getenv('OPENAI_API_KEY')),
        "available_scenarios": [
            "loading", "functionality", "usability",
            "performance", "accessibility", "security"
        ],
        "max_urls_per_batch": 10,
        "version": "1.0.0",
        "environment": os.getenv('FLASK_ENV', 'production')
    })


@app.route('/api/health', methods=['GET'])
def health_check():
    """健康检查接口"""
    return jsonify({
        "status": "healthy",
        "timestamp": __import__('datetime').datetime.now().isoformat()
    })


@app.errorhandler(404)
def not_found(error):
    """404错误处理"""
    return jsonify({"error": "接口不存在"}), 404


@app.errorhandler(500)
def internal_error(error):
    """500错误处理"""
    return jsonify({"error": "服务器内部错误"}), 500


if __name__ == '__main__':
    port = int(os.getenv('PORT', 5000))
    debug = os.getenv('FLASK_DEBUG', 'True').lower() == 'true'
    
    print(f"""
    ╔══════════════════════════════════════════╗
    ║   AI网页产品测试工具                      ║
    ║   访问地址: http://localhost:{port}       ║
    ║   AI功能: {'✓ 已启用' if os.getenv('OPENAI_API_KEY') else '✗ 未配置'}                    ║
    ╚══════════════════════════════════════════╝
    """)
    
    app.run(host='0.0.0.0', port=port, debug=debug)
