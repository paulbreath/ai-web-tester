"""
AI网页测试工具核心模块
提供基于Selenium的自动化测试和OpenAI的智能分析
"""

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from webdriver_manager.chrome import ChromeDriverManager
from bs4 import BeautifulSoup
from openai import OpenAI
import time
import json
import os
from datetime import datetime

# 初始化OpenAI客户端（延迟初始化）
client = None

def get_openai_client():
    global client
    if client is None:
        client = OpenAI()
    return client


class AITester:
    """AI增强的网页测试器"""
    
    def __init__(self):
        """初始化测试器和浏览器"""
        options = Options()
        options.add_argument('--headless')
        options.add_argument('--no-sandbox')
        options.add_argument('--disable-dev-shm-usage')
        options.add_argument('--disable-gpu')
        options.add_argument('--window-size=1920,1080')
        
        # 使用webdriver-manager自动管理ChromeDriver
        try:
            service = Service(ChromeDriverManager().install())
            self.driver = webdriver.Chrome(service=service, options=options)
        except Exception as e:
            print(f"使用webdriver-manager失败: {e}，尝试使用系统chromedriver")
            # 如果失败，尝试直接使用系统chromedriver
            self.driver = webdriver.Chrome(options=options)
        self.driver.set_page_load_timeout(30)
        
        self.results = {"tests": [], "bugs": []}
        self.bug_id = 1
        
    def __del__(self):
        """清理资源"""
        try:
            if hasattr(self, 'driver'):
                self.driver.quit()
        except:
            pass
    
    def analyze_with_ai(self, html_content, url, test_type="comprehensive"):
        """使用GPT分析网页内容"""
        prompt = f"""你是一位专业的网页测试工程师。请分析以下网页并给出测试建议：

URL: {url}
测试类型: {test_type}

网页内容摘要（前2000字符）:
{html_content[:2000]}

请分析以下方面：
1. 可能存在的功能问题
2. 用户体验问题
3. 性能问题
4. 安全性问题

请以JSON格式返回（不要使用markdown代码块，直接返回JSON）：
{{
    "analysis": "总体分析",
    "issues": [
        {{"type": "问题类型", "description": "问题描述", "severity": "High/Medium/Low", "suggestion": "修复建议"}}
    ],
    "test_scenarios": ["建议的测试场景1", "建议的测试场景2"],
    "confidence_score": 0.85
}}
"""
        
        try:
            client = get_openai_client()
            response = client.chat.completions.create(
                model="gpt-4.1-mini",
                messages=[
                    {"role": "system", "content": "你是一个专业的网页测试工程师，擅长发现网页中的问题并给出改进建议。"},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.3
            )
            
            content = response.choices[0].message.content.strip()
            # 移除可能的markdown代码块标记
            if content.startswith("```json"):
                content = content[7:]
            if content.startswith("```"):
                content = content[3:]
            if content.endswith("```"):
                content = content[:-3]
            content = content.strip()
            
            return json.loads(content)
        except Exception as e:
            print(f"AI分析失败: {e}")
            return {
                "analysis": f"AI分析暂时不可用: {str(e)}",
                "issues": [],
                "test_scenarios": [],
                "confidence_score": 0
            }
    
    def test_loading_speed(self, url):
        """测试页面加载速度"""
        try:
            start_time = time.time()
            self.driver.get(url)
            WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.TAG_NAME, "body"))
            )
            load_time = time.time() - start_time
            
            status = "Pass" if load_time < 3 else "Warning" if load_time < 5 else "Fail"
            self.results["tests"].append({
                "category": "Performance",
                "item": "页面加载时间",
                "expected": "<3秒",
                "actual": f"{load_time:.2f}秒",
                "status": status,
                "suggestion": "优化图片大小和使用CDN" if load_time > 3 else "加载速度良好"
            })
        except TimeoutException:
            self.results["tests"].append({
                "category": "Performance",
                "item": "页面加载时间",
                "expected": "<10秒",
                "actual": "超时",
                "status": "Fail",
                "suggestion": "页面加载超时，请检查服务器响应"
            })
    
    def test_functionality(self):
        """测试基本功能"""
        try:
            # 检查交互元素
            buttons = self.driver.find_elements(By.TAG_NAME, "button")
            links = self.driver.find_elements(By.TAG_NAME, "a")
            inputs = self.driver.find_elements(By.TAG_NAME, "input")
            
            interactive_count = len(buttons) + len(links) + len(inputs)
            
            self.results["tests"].append({
                "category": "Functionality",
                "item": "交互元素数量",
                "expected": ">0",
                "actual": f"{interactive_count}个元素",
                "status": "Pass" if interactive_count > 0 else "Warning",
                "suggestion": "发现交互元素正常" if interactive_count > 0 else "页面缺少交互元素"
            })
            
            # 检查表单
            forms = self.driver.find_elements(By.TAG_NAME, "form")
            if forms:
                self.results["tests"].append({
                    "category": "Functionality",
                    "item": "表单检测",
                    "expected": "表单可用",
                    "actual": f"发现{len(forms)}个表单",
                    "status": "Pass",
                    "suggestion": "建议测试表单提交功能"
                })
        except Exception as e:
            self.results["tests"].append({
                "category": "Functionality",
                "item": "功能测试",
                "expected": "正常",
                "actual": f"错误: {str(e)}",
                "status": "Fail",
                "suggestion": "功能测试出现异常"
            })
    
    def test_usability(self):
        """测试可用性"""
        try:
            # 检查页面标题
            title = self.driver.title
            has_title = len(title) > 0
            
            self.results["tests"].append({
                "category": "Usability",
                "item": "页面标题",
                "expected": "有意义的标题",
                "actual": title if has_title else "无标题",
                "status": "Pass" if has_title else "Warning",
                "suggestion": "标题正常" if has_title else "建议添加有意义的页面标题"
            })
            
            # 检查图片alt属性
            images = self.driver.find_elements(By.TAG_NAME, "img")
            images_with_alt = sum(1 for img in images if img.get_attribute("alt"))
            
            if images:
                alt_ratio = images_with_alt / len(images)
                self.results["tests"].append({
                    "category": "Usability",
                    "item": "图片可访问性",
                    "expected": "所有图片有alt属性",
                    "actual": f"{images_with_alt}/{len(images)}个图片有alt",
                    "status": "Pass" if alt_ratio > 0.8 else "Warning",
                    "suggestion": "图片alt属性良好" if alt_ratio > 0.8 else "建议为所有图片添加alt属性"
                })
        except Exception as e:
            print(f"可用性测试错误: {e}")
    
    def test_performance(self):
        """测试性能指标"""
        try:
            # 获取页面大小
            page_size = len(self.driver.page_source.encode('utf-8'))
            page_size_mb = page_size / (1024 * 1024)
            
            self.results["tests"].append({
                "category": "Performance",
                "item": "页面大小",
                "expected": "<2MB",
                "actual": f"{page_size_mb:.2f}MB",
                "status": "Pass" if page_size_mb < 2 else "Warning",
                "suggestion": "页面大小合理" if page_size_mb < 2 else "建议压缩页面资源"
            })
            
            # 检查资源数量
            scripts = self.driver.find_elements(By.TAG_NAME, "script")
            stylesheets = self.driver.find_elements(By.TAG_NAME, "link")
            
            self.results["tests"].append({
                "category": "Performance",
                "item": "资源数量",
                "expected": "合理范围",
                "actual": f"{len(scripts)}个脚本, {len(stylesheets)}个样式表",
                "status": "Pass",
                "suggestion": "资源数量正常"
            })
        except Exception as e:
            print(f"性能测试错误: {e}")
    
    def test_accessibility(self):
        """测试无障碍访问"""
        try:
            html = self.driver.page_source
            soup = BeautifulSoup(html, 'html.parser')
            
            # 检查语义化标签
            semantic_tags = ['header', 'nav', 'main', 'article', 'section', 'aside', 'footer']
            found_tags = [tag for tag in semantic_tags if soup.find(tag)]
            
            self.results["tests"].append({
                "category": "Accessibility",
                "item": "语义化HTML",
                "expected": "使用语义化标签",
                "actual": f"使用了{len(found_tags)}种语义化标签",
                "status": "Pass" if len(found_tags) >= 3 else "Warning",
                "suggestion": "语义化标签使用良好" if len(found_tags) >= 3 else "建议使用更多语义化HTML标签"
            })
            
            # 检查ARIA标签
            aria_elements = soup.find_all(attrs={"role": True})
            
            self.results["tests"].append({
                "category": "Accessibility",
                "item": "ARIA标签",
                "expected": "适当使用ARIA",
                "actual": f"发现{len(aria_elements)}个ARIA元素",
                "status": "Pass" if len(aria_elements) > 0 else "Info",
                "suggestion": "ARIA标签使用正常" if len(aria_elements) > 0 else "可以考虑添加ARIA标签提升可访问性"
            })
        except Exception as e:
            print(f"无障碍访问测试错误: {e}")
    
    def test_security(self):
        """测试安全性"""
        try:
            current_url = self.driver.current_url
            is_https = current_url.startswith('https://')
            
            self.results["tests"].append({
                "category": "Security",
                "item": "HTTPS加密",
                "expected": "使用HTTPS",
                "actual": "HTTPS" if is_https else "HTTP",
                "status": "Pass" if is_https else "Warning",
                "suggestion": "连接安全" if is_https else "建议使用HTTPS加密连接"
            })
            
            # 检查混合内容
            html = self.driver.page_source
            has_http_resources = 'http://' in html and is_https
            
            if is_https:
                self.results["tests"].append({
                    "category": "Security",
                    "item": "混合内容检测",
                    "expected": "无HTTP资源",
                    "actual": "发现HTTP资源" if has_http_resources else "无HTTP资源",
                    "status": "Warning" if has_http_resources else "Pass",
                    "suggestion": "建议将所有资源改为HTTPS" if has_http_resources else "无混合内容问题"
                })
        except Exception as e:
            print(f"安全性测试错误: {e}")
    
    def run_tests(self, url, scenarios=None):
        """运行所有测试"""
        if scenarios is None:
            scenarios = ["loading", "functionality", "usability", "performance", "accessibility", "security"]
        
        try:
            print(f"开始测试: {url}")
            
            # 首次访问页面
            self.driver.get(url)
            time.sleep(2)
            
            # 获取页面内容用于AI分析
            html_content = self.driver.page_source
            soup = BeautifulSoup(html_content, 'html.parser')
            page_title = soup.title.string if soup.title else "无标题"
            all_text = soup.get_text()[:5000]
            
            # AI分析
            print("正在进行AI分析...")
            ai_analysis = self.analyze_with_ai(all_text, url)
            
            # 运行各项测试
            if "loading" in scenarios:
                self.test_loading_speed(url)
            if "functionality" in scenarios:
                self.test_functionality()
            if "usability" in scenarios:
                self.test_usability()
            if "performance" in scenarios:
                self.test_performance()
            if "accessibility" in scenarios:
                self.test_accessibility()
            if "security" in scenarios:
                self.test_security()
            
            # 将AI发现的问题添加到bug列表
            for issue in ai_analysis.get("issues", []):
                self.results["bugs"].append({
                    "id": self.bug_id,
                    "desc": f"[AI预测] {issue.get('description', '')}",
                    "steps": "AI分析发现的潜在问题",
                    "severity": issue.get("severity", "Medium"),
                    "category": issue.get("type", "General"),
                    "suggestion": issue.get("suggestion", "")
                })
                self.bug_id += 1
            
            return {
                "manual_results": self.results,
                "ai_analysis": {
                    "analysis": ai_analysis.get("analysis", ""),
                    "suggested_scenarios": ai_analysis.get("test_scenarios", []),
                    "confidence": ai_analysis.get("confidence_score", 0)
                },
                "page_info": {
                    "title": page_title,
                    "url": url,
                    "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                }
            }
        except Exception as e:
            print(f"测试过程出错: {e}")
            return {
                "error": str(e),
                "manual_results": self.results,
                "ai_analysis": {"analysis": "测试中断", "suggested_scenarios": [], "confidence": 0},
                "page_info": {"title": "错误", "url": url, "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
            }


def run_ai_tests(url, scenarios=None):
    """运行AI测试的便捷函数"""
    tester = AITester()
    try:
        return tester.run_tests(url, scenarios)
    finally:
        del tester


def generate_ai_report(test_results, format="json"):
    """生成测试报告"""
    if format == "json":
        return test_results
    elif format == "html":
        # 简单的HTML报告生成
        html = f"""
        <h2>测试报告</h2>
        <p><strong>URL:</strong> {test_results.get('page_info', {}).get('url', 'N/A')}</p>
        <p><strong>时间:</strong> {test_results.get('page_info', {}).get('timestamp', 'N/A')}</p>
        <h3>AI分析</h3>
        <p>{test_results.get('ai_analysis', {}).get('analysis', 'N/A')}</p>
        """
        return html
    else:
        return test_results
