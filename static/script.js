// AI网页测试工具 - 前端交互脚本

// DOM元素
const testForm = document.getElementById('testForm');
const urlInput = document.getElementById('urlInput');
const loadingState = document.getElementById('loadingState');
const resultsSection = document.getElementById('resultsSection');
const startTestBtn = document.getElementById('startTestBtn');
const batchTestBtn = document.getElementById('batchTestBtn');
const batchModal = document.getElementById('batchModal');
const closeBatchModal = document.getElementById('closeBatchModal');
const cancelBatchBtn = document.getElementById('cancelBatchBtn');
const submitBatchBtn = document.getElementById('submitBatchBtn');
const batchUrls = document.getElementById('batchUrls');
const exportJsonBtn = document.getElementById('exportJsonBtn');
const shareBtn = document.getElementById('shareBtn');

// 全局变量
let currentTestResults = null;

// 表单提交处理
testForm.addEventListener('submit', async (e) => {
    e.preventDefault();
    
    const url = urlInput.value.trim();
    if (!url) {
        alert('请输入URL');
        return;
    }
    
    // 获取选中的测试场景
    const scenarios = Array.from(document.querySelectorAll('input[name="scenario"]:checked'))
        .map(cb => cb.value);
    
    if (scenarios.length === 0) {
        alert('请至少选择一个测试场景');
        return;
    }
    
    await runTest(url, scenarios);
});

// 运行测试
async function runTest(url, scenarios) {
    // 显示加载状态
    loadingState.style.display = 'block';
    resultsSection.style.display = 'none';
    startTestBtn.disabled = true;
    
    try {
        const response = await fetch('/api/test', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                url: url,
                scenarios: scenarios,
                use_ai: true
            })
        });
        
        if (!response.ok) {
            throw new Error(`HTTP错误: ${response.status}`);
        }
        
        const data = await response.json();
        
        if (data.error) {
            throw new Error(data.error);
        }
        
        currentTestResults = data;
        displayResults(data);
        
    } catch (error) {
        console.error('测试错误:', error);
        alert(`测试失败: ${error.message}`);
    } finally {
        loadingState.style.display = 'none';
        startTestBtn.disabled = false;
    }
}

// 显示测试结果
function displayResults(data) {
    resultsSection.style.display = 'block';
    
    // 显示页面信息
    displayPageInfo(data.page_info);
    
    // 显示AI分析
    displayAIAnalysis(data.ai_analysis);
    
    // 显示测试结果
    displayTestResults(data.manual_results);
    
    // 显示Bug列表
    displayBugList(data.manual_results.bugs);
    
    // 滚动到结果区域
    resultsSection.scrollIntoView({ behavior: 'smooth' });
}

// 显示页面信息
function displayPageInfo(pageInfo) {
    const pageInfoDiv = document.getElementById('pageInfo');
    pageInfoDiv.innerHTML = `
        <h3>📄 页面信息</h3>
        <p><strong>标题:</strong> ${escapeHtml(pageInfo.title)}</p>
        <p><strong>URL:</strong> <a href="${escapeHtml(pageInfo.url)}" target="_blank">${escapeHtml(pageInfo.url)}</a></p>
        <p><strong>测试时间:</strong> ${escapeHtml(pageInfo.timestamp)}</p>
    `;
}

// 显示AI分析
function displayAIAnalysis(aiAnalysis) {
    const aiAnalysisDiv = document.getElementById('aiAnalysis');
    
    if (!aiAnalysis || !aiAnalysis.analysis) {
        aiAnalysisDiv.innerHTML = '';
        return;
    }
    
    const confidence = aiAnalysis.confidence || 0;
    const confidencePercent = (confidence * 100).toFixed(0);
    
    let scenariosHtml = '';
    if (aiAnalysis.suggested_scenarios && aiAnalysis.suggested_scenarios.length > 0) {
        scenariosHtml = `
            <div style="margin-top: 12px;">
                <strong>建议测试场景:</strong>
                <ul style="margin: 8px 0; padding-left: 20px;">
                    ${aiAnalysis.suggested_scenarios.map(s => `<li>${escapeHtml(s)}</li>`).join('')}
                </ul>
            </div>
        `;
    }
    
    aiAnalysisDiv.innerHTML = `
        <h3>
            🤖 AI智能分析
            <span class="confidence-score">置信度: ${confidencePercent}%</span>
        </h3>
        <p>${escapeHtml(aiAnalysis.analysis)}</p>
        ${scenariosHtml}
    `;
}

// 显示测试结果
function displayTestResults(results) {
    const testResultsDiv = document.getElementById('testResults');
    
    if (!results.tests || results.tests.length === 0) {
        testResultsDiv.innerHTML = '<p>暂无测试结果</p>';
        return;
    }
    
    const tableRows = results.tests.map(test => {
        const statusClass = getStatusClass(test.status);
        return `
            <tr>
                <td>${escapeHtml(test.category)}</td>
                <td>${escapeHtml(test.item)}</td>
                <td>${escapeHtml(test.expected)}</td>
                <td>${escapeHtml(test.actual)}</td>
                <td><span class="status-badge ${statusClass}">${escapeHtml(test.status)}</span></td>
                <td>${escapeHtml(test.suggestion || '-')}</td>
            </tr>
        `;
    }).join('');
    
    testResultsDiv.innerHTML = `
        <h3>📊 测试结果详情</h3>
        <div class="results-table">
            <table>
                <thead>
                    <tr>
                        <th>类别</th>
                        <th>测试项</th>
                        <th>期望值</th>
                        <th>实际值</th>
                        <th>状态</th>
                        <th>建议</th>
                    </tr>
                </thead>
                <tbody>
                    ${tableRows}
                </tbody>
            </table>
        </div>
    `;
}

// 显示Bug列表
function displayBugList(bugs) {
    const bugListDiv = document.getElementById('bugList');
    
    if (!bugs || bugs.length === 0) {
        bugListDiv.innerHTML = '<p style="color: var(--success-color); font-weight: 600;">✅ 未发现明显问题</p>';
        return;
    }
    
    const bugItems = bugs.map(bug => {
        const severityClass = `severity-${bug.severity.toLowerCase()}`;
        return `
            <div class="bug-item ${severityClass}">
                <h4>🐛 Bug #${bug.id}: ${escapeHtml(bug.desc)}</h4>
                <p><strong>严重程度:</strong> ${escapeHtml(bug.severity)}</p>
                <p><strong>类别:</strong> ${escapeHtml(bug.category)}</p>
                <p><strong>重现步骤:</strong> ${escapeHtml(bug.steps)}</p>
                ${bug.suggestion ? `<p><strong>修复建议:</strong> ${escapeHtml(bug.suggestion)}</p>` : ''}
            </div>
        `;
    }).join('');
    
    bugListDiv.innerHTML = `
        <h3>🐛 发现的问题 (${bugs.length})</h3>
        ${bugItems}
    `;
}

// 获取状态样式类
function getStatusClass(status) {
    const statusLower = status.toLowerCase();
    if (statusLower === 'pass') return 'status-pass';
    if (statusLower === 'warning') return 'status-warning';
    if (statusLower === 'fail') return 'status-fail';
    return 'status-info';
}

// HTML转义
function escapeHtml(text) {
    if (!text) return '';
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

// 批量测试
batchTestBtn.addEventListener('click', () => {
    batchModal.style.display = 'flex';
});

closeBatchModal.addEventListener('click', () => {
    batchModal.style.display = 'none';
});

cancelBatchBtn.addEventListener('click', () => {
    batchModal.style.display = 'none';
});

submitBatchBtn.addEventListener('click', async () => {
    const urls = batchUrls.value
        .split('\n')
        .map(url => url.trim())
        .filter(url => url.length > 0);
    
    if (urls.length === 0) {
        alert('请输入至少一个URL');
        return;
    }
    
    if (urls.length > 10) {
        alert('批量测试最多支持10个URL');
        return;
    }
    
    batchModal.style.display = 'none';
    loadingState.style.display = 'block';
    resultsSection.style.display = 'none';
    
    try {
        const response = await fetch('/api/test/batch', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ urls: urls })
        });
        
        if (!response.ok) {
            throw new Error(`HTTP错误: ${response.status}`);
        }
        
        const data = await response.json();
        displayBatchResults(data);
        
    } catch (error) {
        console.error('批量测试错误:', error);
        alert(`批量测试失败: ${error.message}`);
    } finally {
        loadingState.style.display = 'none';
    }
});

// 显示批量测试结果
function displayBatchResults(data) {
    resultsSection.style.display = 'block';
    
    const successCount = data.success || 0;
    const totalCount = data.total || 0;
    
    let resultsHtml = `
        <h3>📊 批量测试结果</h3>
        <p><strong>总计:</strong> ${totalCount} 个URL | <strong>成功:</strong> ${successCount} | <strong>失败:</strong> ${totalCount - successCount}</p>
        <div style="margin-top: 20px;">
    `;
    
    data.results.forEach((result, index) => {
        const statusColor = result.status === 'success' ? 'var(--success-color)' : 'var(--danger-color)';
        resultsHtml += `
            <div style="border: 1px solid var(--border-color); padding: 16px; margin-bottom: 16px; border-radius: 8px;">
                <h4 style="color: ${statusColor};">${index + 1}. ${escapeHtml(result.url)}</h4>
                <p><strong>状态:</strong> <span style="color: ${statusColor};">${result.status === 'success' ? '✓ 成功' : '✗ 失败'}</span></p>
                ${result.error ? `<p style="color: var(--danger-color);">错误: ${escapeHtml(result.error)}</p>` : ''}
            </div>
        `;
    });
    
    resultsHtml += '</div>';
    
    document.getElementById('pageInfo').innerHTML = '';
    document.getElementById('aiAnalysis').innerHTML = '';
    document.getElementById('testResults').innerHTML = resultsHtml;
    document.getElementById('bugList').innerHTML = '';
    
    resultsSection.scrollIntoView({ behavior: 'smooth' });
}

// 导出JSON
exportJsonBtn.addEventListener('click', () => {
    if (!currentTestResults) {
        alert('没有可导出的测试结果');
        return;
    }
    
    const dataStr = JSON.stringify(currentTestResults, null, 2);
    const blob = new Blob([dataStr], { type: 'application/json' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `test-report-${Date.now()}.json`;
    a.click();
    URL.revokeObjectURL(url);
});

// 分享报告
shareBtn.addEventListener('click', () => {
    if (!currentTestResults) {
        alert('没有可分享的测试结果');
        return;
    }
    
    const url = currentTestResults.page_info?.url || '';
    const text = `我使用AI网页测试工具测试了 ${url}，查看完整报告！`;
    
    if (navigator.share) {
        navigator.share({
            title: 'AI网页测试报告',
            text: text,
            url: window.location.href
        }).catch(err => console.log('分享失败:', err));
    } else {
        // 复制到剪贴板
        navigator.clipboard.writeText(text).then(() => {
            alert('报告链接已复制到剪贴板！');
        }).catch(() => {
            alert('分享功能不可用');
        });
    }
});

// 点击模态框外部关闭
batchModal.addEventListener('click', (e) => {
    if (e.target === batchModal) {
        batchModal.style.display = 'none';
    }
});

// 页面加载完成
console.log('AI网页测试工具已就绪');
