# AI网页产品测试工具

一个基于Web的AI驱动的网页产品自动化测试工具，结合Selenium自动化测试与OpenAI GPT模型的智能分析，提供全面的网页质量检测。

## 功能特点

- ✅ **AI智能分析**: 使用GPT模型分析网页内容，预测潜在问题
- ✅ **多维度测试**: 性能、功能、可用性、安全性、无障碍访问等
- ✅ **批量测试**: 支持同时测试多个URL
- ✅ **响应式界面**: 现代化的Web界面，支持移动端
- ✅ **详细报告**: 生成完整的测试报告，支持JSON和HTML导出
- ✅ **自动化驱动**: 自动管理Chrome WebDriver，无需手动配置

## 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 配置环境变量

复制 `.env.example` 为 `.env` 并填入你的OpenAI API密钥：

```bash
cp .env.example .env
# 编辑 .env 文件，填入 OPENAI_API_KEY
```

### 3. 运行应用

```bash
python run.py
```

### 4. 访问应用

打开浏览器访问: http://localhost:5000

## 项目结构

```
ai_web_tester/
├── app.py              # Flask后端主应用
├── tester.py           # AI测试逻辑核心
├── run.py              # 启动脚本
├── requirements.txt    # Python依赖
├── .env                # 环境变量配置
├── static/             # 静态资源
│   ├── style.css       # 样式文件
│   └── script.js       # 前端交互脚本
└── templates/          # HTML模板
    └── index.html      # 主页面
```

## 测试场景

工具支持以下测试场景：

1. **加载性能测试** - 页面加载时间、资源大小
2. **功能测试** - 交互元素、表单、链接
3. **可用性测试** - 用户体验、界面友好度
4. **性能测试** - 响应时间、资源优化
5. **无障碍访问测试** - ARIA标签、语义化HTML
6. **安全性测试** - HTTPS、安全头、混合内容

## API接口

### 单个URL测试

```bash
POST /api/test
Content-Type: application/json

{
  "url": "https://example.com",
  "scenarios": ["loading", "functionality", "usability"],
  "use_ai": true
}
```

### 批量测试

```bash
POST /api/test/batch
Content-Type: application/json

{
  "urls": ["https://example1.com", "https://example2.com"]
}
```

### 查看历史记录

```bash
GET /api/history
```

## 技术栈

- **后端**: Flask, Selenium, OpenAI API
- **前端**: HTML5, CSS3, JavaScript (原生)
- **测试**: Selenium WebDriver, Chrome
- **AI**: OpenAI GPT-4.1-mini

## 注意事项

- 需要Chrome浏览器（WebDriver会自动下载）
- 需要有效的OpenAI API密钥
- 建议在测试环境中使用，避免对生产环境造成影响
- 批量测试限制最多10个URL

## 许可证

MIT License

## 贡献

欢迎提交Issue和Pull Request！

---

*由Manus AI生成 - 2026年1月11日*
