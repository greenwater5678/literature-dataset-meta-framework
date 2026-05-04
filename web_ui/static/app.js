/**
 * 论文数据提取系统 - 前端逻辑
 */

// ========== 工具函数 ==========

function showLoading(show = true) {
    document.getElementById('loading').style.display = show ? 'flex' : 'none';
}

function showToast(message, type = 'success') {
    const toast = document.getElementById('toast');
    toast.textContent = message;
    toast.className = 'toast ' + type;
    toast.style.display = 'block';
    setTimeout(() => {
        toast.style.display = 'none';
    }, 3000);
}

function setResult(elementId, html, type = '') {
    const el = document.getElementById(elementId);
    el.innerHTML = html;
    el.className = 'result-box ' + type;
}

// ========== 页面导航 ==========

document.querySelectorAll('.nav-btn').forEach(btn => {
    btn.addEventListener('click', () => {
        const page = btn.dataset.page;
        
        // 切换按钮状态
        document.querySelectorAll('.nav-btn').forEach(b => b.classList.remove('active'));
        btn.classList.add('active');
        
        // 切换页面
        document.querySelectorAll('.page').forEach(p => p.classList.remove('active'));
        document.getElementById('page-' + page).classList.add('active');
        
        // 如果切换到数据管理页，刷新数据
        if (page === 'manage') {
            loadPapers();
        }
        // 如果切换到校验页，刷新草稿状态
        if (page === 'validate') {
            loadDraftStatus();
        }
    });
});

// ========== 论文录入页 ==========

// 检查论文是否已存在
document.getElementById('btn-check-duplicate').addEventListener('click', async () => {
    const paperTitle = document.getElementById('paper-title').value;
    
    if (!paperTitle.trim()) {
        showToast('请输入论文题目', 'error');
        return;
    }
    
    showLoading(true);
    try {
        const response = await fetch('/api/check_duplicate', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ paper_title: paperTitle })
        });
        
        const data = await response.json();
        showLoading(false);
        
        const resultEl = document.getElementById('duplicate-result');
        resultEl.style.display = 'block';
        
        if (data.success) {
            if (data.duplicate) {
                resultEl.innerHTML = `
                    <div style="padding: 12px; background: #fef2f2; border: 1px solid #dc2626; border-radius: 6px; color: #dc2626;">
                        <strong>⚠️ 该论文已存在</strong><br>
                        标题：${data.title}<br>
                        编号：${data.ref_id}<br>
                        无需重复提交，请直接到"数据管理"页查看。
                    </div>
                `;
                showToast('该论文已存在于数据库中', 'warning');
            } else {
                resultEl.innerHTML = `
                    <div style="padding: 12px; background: #f0fdf4; border: 1px solid #16a34a; border-radius: 6px; color: #16a34a;">
                        <strong>✅ 未找到重复</strong><br>
                        该论文尚未入库，可以继续生成 Prompt 并提交分析结果。
                    </div>
                `;
                showToast('该论文尚未入库，可以继续操作');
            }
        } else {
            resultEl.innerHTML = `<div style="color: #dc2626;">❌ 检查失败: ${data.error}</div>`;
            showToast(data.error || '检查失败', 'error');
        }
    } catch (err) {
        showLoading(false);
        showToast('网络错误: ' + err.message, 'error');
    }
});

document.getElementById('btn-generate').addEventListener('click', async () => {
    const paperTitle = document.getElementById('paper-title').value;
    const citationCount = document.getElementById('citation-count').value;
    const citationFormat = document.getElementById('citation-format').value;
    
    if (!paperTitle.trim()) {
        showToast('论文题目不能为空', 'error');
        return;
    }
    
    showLoading(true);
    try {
        const response = await fetch('/api/generate_prompt', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                paper_title: paperTitle,
                citation_count: citationCount,
                citation_format: citationFormat
            })
        });
        
        const data = await response.json();
        showLoading(false);
        
        if (data.success) {
            document.getElementById('prompt-output').textContent = data.prompt;
            document.getElementById('prompt-panel').style.display = 'block';
            showToast('Prompt 生成成功');
        } else {
            showToast(data.error || '生成失败', 'error');
        }
    } catch (err) {
        showLoading(false);
        showToast('网络错误: ' + err.message, 'error');
    }
});

document.getElementById('btn-copy-prompt').addEventListener('click', () => {
    const promptText = document.getElementById('prompt-output').textContent;
    navigator.clipboard.writeText(promptText).then(() => {
        showToast('Prompt 已复制到剪贴板');
    }).catch(() => {
        showToast('复制失败，请手动复制', 'warning');
    });
});

// ========== 数据校验页 ==========

document.getElementById('btn-save-draft').addEventListener('click', async () => {
    const jsonText = document.getElementById('json-input').value;
    
    if (!jsonText.trim()) {
        showToast('JSON 内容不能为空', 'error');
        return;
    }
    
    showLoading(true);
    try {
        const response = await fetch('/api/save_draft', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ json_text: jsonText })
        });
        
        const data = await response.json();
        showLoading(false);
        
        if (data.success) {
            showToast('已保存到草稿文件');
            loadDraftStatus();
        } else {
            showToast(data.error || '保存失败', 'error');
            setResult('validate-result', `<div class="empty-state">❌ ${data.error}</div>`, 'error');
        }
    } catch (err) {
        showLoading(false);
        showToast('网络错误: ' + err.message, 'error');
    }
});

document.getElementById('btn-validate').addEventListener('click', async () => {
    const jsonText = document.getElementById('json-input').value;
    
    if (!jsonText.trim()) {
        showToast('JSON 内容不能为空', 'error');
        return;
    }
    
    showLoading(true);
    try {
        // 先保存到草稿（草稿允许存放格式错误的内容，不检查JSON格式）
        const saveResponse = await fetch('/api/save_draft', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ json_text: jsonText })
        });
        
        const saveData = await saveResponse.json();
        if (!saveData.success) {
            showLoading(false);
            showToast(saveData.error || '保存草稿失败', 'error');
            setResult('validate-result', `<div class="empty-state">❌ 保存草稿失败: ${saveData.error}</div>`, 'error');
            return;
        }
        
        const response = await fetch('/api/validate', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({})
        });
        
        const data = await response.json();
        showLoading(false);
        
        if (data.success) {
            const output = data.output || '';
            const isValid = data.valid;
            
            // 隐藏之前的修复面板
            document.getElementById('fix-result-panel').style.display = 'none';
            
            // 显示结果摘要
            if (isValid) {
                setResult('validate-result', `
                    <div style="color: var(--success); font-weight: 600;">✅ JSON 语法校验通过</div>
                    <div style="margin-top: 8px; font-size: 0.9rem; color: var(--text-light);">可以进行入库操作</div>
                `, 'success');
            } else {
                setResult('validate-result', `
                    <div style="color: var(--danger); font-weight: 600;">❌ JSON 语法错误</div>
                    <div style="margin-top: 12px;">
                        <button id="btn-auto-fix" class="btn btn-info">🔧 尝试自动修复</button>
                    </div>
                    <div style="margin-top: 8px; font-size: 0.9rem;">或查看详细输出，手动修改后重新校验</div>
                `, 'error');
                
                // 绑定自动修复按钮事件
                document.getElementById('btn-auto-fix').addEventListener('click', async () => {
                    showLoading(true);
                    try {
                        const fixResponse = await fetch('/api/fix_json', {
                            method: 'POST',
                            headers: { 'Content-Type': 'application/json' },
                            body: JSON.stringify({ json_text: jsonText })
                        });
                        
                        const fixData = await fixResponse.json();
                        showLoading(false);
                        
                        if (fixData.success && fixData.fixed) {
                            document.getElementById('fix-output').textContent = fixData.fixed_json;
                            document.getElementById('fix-description').textContent = fixData.description;
                            document.getElementById('fix-result-panel').style.display = 'block';
                            showToast('自动修复成功，请确认是否入库');
                        } else {
                            showToast(fixData.description || '自动修复失败', 'warning');
                        }
                    } catch (err) {
                        showLoading(false);
                        showToast('自动修复请求失败: ' + err.message, 'error');
                    }
                });
            }
            
            // 显示详细输出
            document.getElementById('validate-detail').textContent = output;
            document.getElementById('validate-detail-panel').style.display = 'block';
            loadDraftStatus();
        } else {
            showToast(data.error || '校验失败', 'error');
        }
    } catch (err) {
        showLoading(false);
        showToast('网络错误: ' + err.message, 'error');
    }
});

// 确认使用修复版本并入库
document.getElementById('btn-confirm-fix').addEventListener('click', async () => {
    const fixedJson = document.getElementById('fix-output').textContent;
    if (!fixedJson.trim()) {
        showToast('修复后的 JSON 为空', 'error');
        return;
    }
    
    // 将修复后的 JSON 填入输入框
    document.getElementById('json-input').value = fixedJson;
    document.getElementById('fix-result-panel').style.display = 'none';
    
    // 保存到草稿并入库
    showLoading(true);
    try {
        // 保存修复后的版本到草稿
        await fetch('/api/save_draft', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ json_text: fixedJson })
        });
        
        // 直接入库
        const response = await fetch('/api/commit', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({})
        });
        
        const data = await response.json();
        showLoading(false);
        
        if (data.success) {
            const output = data.output || '';
            
            if (data.committed) {
                setResult('validate-result', `
                    <div style="color: var(--success); font-weight: 600;">✅ 修复后入库成功</div>
                    <div style="margin-top: 8px; font-size: 0.9rem; color: var(--text-light);">论文已追加到正式数据文件</div>
                `, 'success');
                showToast('修复后入库成功');
                document.getElementById('json-input').value = '';
            } else if (data.duplicate) {
                setResult('validate-result', `
                    <div style="color: var(--warning); font-weight: 600;">⚠️ 重复检测</div>
                    <div style="margin-top: 8px; font-size: 0.9rem;">该论文已存在于正式数据文件中，无需重复提交</div>
                `, 'warning');
                showToast('检测到重复论文', 'warning');
            } else {
                setResult('validate-result', `
                    <div style="color: var(--danger); font-weight: 600;">❌ 入库失败</div>
                    <div style="margin-top: 8px; font-size: 0.9rem;">请检查详细输出</div>
                `, 'error');
                showToast('入库失败', 'error');
            }
            
            document.getElementById('validate-detail').textContent = output;
            document.getElementById('validate-detail-panel').style.display = 'block';
            loadDraftStatus();
        } else {
            showToast(data.error || '入库失败', 'error');
        }
    } catch (err) {
        showLoading(false);
        showToast('网络错误: ' + err.message, 'error');
    }
});

// 放弃修复，手动修改
document.getElementById('btn-cancel-fix').addEventListener('click', () => {
    document.getElementById('fix-result-panel').style.display = 'none';
    showToast('已取消自动修复，请手动修改 JSON 后重新校验', 'warning');
});

document.getElementById('btn-commit').addEventListener('click', async () => {
    showLoading(true);
    try {
        const response = await fetch('/api/commit', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({})
        });
        
        const data = await response.json();
        showLoading(false);
        
        if (data.success) {
            const output = data.output || '';
            
            if (data.committed) {
                setResult('validate-result', `
                    <div style="color: var(--success); font-weight: 600;">✅ 入库成功</div>
                    <div style="margin-top: 8px; font-size: 0.9rem; color: var(--text-light);">论文已追加到正式数据文件</div>
                `, 'success');
                showToast('入库成功');
                document.getElementById('json-input').value = '';
            } else if (data.duplicate) {
                setResult('validate-result', `
                    <div style="color: var(--warning); font-weight: 600;">⚠️ 重复检测</div>
                    <div style="margin-top: 8px; font-size: 0.9rem;">该论文已存在于正式数据文件中，无需重复提交</div>
                `, 'warning');
                showToast('检测到重复论文', 'warning');
            } else {
                setResult('validate-result', `
                    <div style="color: var(--danger); font-weight: 600;">❌ 入库失败</div>
                    <div style="margin-top: 8px; font-size: 0.9rem;">请检查详细输出</div>
                `, 'error');
                showToast('入库失败', 'error');
            }
            
            // 显示详细输出
            document.getElementById('validate-detail').textContent = output;
            document.getElementById('validate-detail-panel').style.display = 'block';
            loadDraftStatus();
        } else {
            showToast(data.error || '入库失败', 'error');
        }
    } catch (err) {
        showLoading(false);
        showToast('网络错误: ' + err.message, 'error');
    }
});

document.getElementById('btn-clear-draft').addEventListener('click', async () => {
    if (!confirm('确定要清空草稿文件吗？')) return;
    
    showLoading(true);
    try {
        const response = await fetch('/api/clear_draft', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' }
        });
        
        const data = await response.json();
        showLoading(false);
        
        if (data.success) {
            showToast('草稿已清空');
            document.getElementById('json-input').value = '';
            loadDraftStatus();
        } else {
            showToast(data.error || '清空失败', 'error');
        }
    } catch (err) {
        showLoading(false);
        showToast('网络错误: ' + err.message, 'error');
    }
});

async function loadDraftStatus() {
    try {
        const response = await fetch('/api/draft_status');
        const data = await response.json();
        
        const statusEl = document.getElementById('draft-status');
        
        if (!data.exists || data.line_count === 0) {
            statusEl.innerHTML = '<div class="empty-state">草稿文件为空</div>';
        } else {
            statusEl.innerHTML = `
                <div style="margin-bottom: 8px;"><strong>草稿行数:</strong> ${data.line_count}</div>
                <div style="margin-bottom: 8px;"><strong>论文标题:</strong> ${data.title || '未识别'}</div>
                <div style="font-size: 0.85rem; color: var(--text-light);">预览: ${data.preview || ''}</div>
            `;
        }
    } catch (err) {
        document.getElementById('draft-status').innerHTML = `<div class="empty-state">加载失败: ${err.message}</div>`;
    }
}

// ========== 数据管理页 ==========

async function loadPapers() {
    showLoading(true);
    try {
        const [papersRes, draftRes] = await Promise.all([
            fetch('/api/list_papers'),
            fetch('/api/draft_status')
        ]);
        
        const papersData = await papersRes.json();
        const draftData = await draftRes.json();
        showLoading(false);
        
        // 更新统计
        document.getElementById('stat-total').textContent = papersData.total || 0;
        document.getElementById('stat-draft').textContent = (draftData.exists && draftData.line_count > 0) ? draftData.line_count : 0;
        
        // 计算最后编号
        let lastId = '-';
        if (papersData.papers && papersData.papers.length > 0) {
            const lastPaper = papersData.papers[papersData.papers.length - 1];
            lastId = lastPaper.local_ref_id || '-';
        }
        document.getElementById('stat-last-id').textContent = lastId;
        
        // 更新表格
        const tbody = document.getElementById('papers-tbody');
        if (!papersData.papers || papersData.papers.length === 0) {
            tbody.innerHTML = '<tr><td colspan="6" class="empty-state">暂无已入库论文</td></tr>';
        } else {
            tbody.innerHTML = papersData.papers.map(p => `
                <tr>
                    <td>${p.index}</td>
                    <td><code>${p.local_ref_id}</code></td>
                    <td>${p.title}</td>
                    <td>${p.doi || '-'}</td>
                    <td>${p.citation_count !== null && p.citation_count !== undefined ? p.citation_count : '-'}</td>
                    <td>${p.created_at || '-'}</td>
                </tr>
            `).join('');
        }
    } catch (err) {
        showLoading(false);
        showToast('加载数据失败: ' + err.message, 'error');
    }
}

document.getElementById('btn-refresh').addEventListener('click', loadPapers);

// ========== 初始化 ==========

loadDraftStatus();
