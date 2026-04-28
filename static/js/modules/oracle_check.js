// Oracle检查功能 - 前端JS

let currentCheckResult = null;
let currentReportName = null;

// ======================== 初始化 ========================

document.addEventListener('DOMContentLoaded', function() {
    const form = document.getElementById('oracleCheckForm');
    if (form) {
        form.addEventListener('submit', function(e) {
            e.preventDefault();
            startOracleCheck();
        });
    }
});

// ======================== 连接测试 ========================

function testOracleConnection() {
    const formData = getFormData();
    
    // 验证必填字段
    if (!formData.host || !formData.port || !formData.service_name || !formData.username || !formData.password) {
        showError('请填写所有必填字段');
        return;
    }
    
    showLoading('正在测试连接...');
    
    fetch('/api/oracle/test-connection', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify(formData)
    })
    .then(response => response.json())
    .then(data => {
        if (data.code === 'CONNECTION_OK') {
            showSuccess('✓ 连接测试成功!');
        } else {
            showError('✗ ' + (data.message || '连接测试失败'));
        }
    })
    .catch(error => {
        showError('网络请求失败: ' + error.message);
    });
}

// ======================== 开始检查 ========================

function startOracleCheck() {
    const formData = getFormData();
    
    // 验证必填字段
    if (!formData.host || !formData.port || !formData.service_name || !formData.username || !formData.password) {
        showError('请填写所有必填字段');
        return;
    }
    
    // 隐藏空状态和结果，显示进度
    document.getElementById('oracleEmpty').style.display = 'none';
    document.getElementById('oracleResult').style.display = 'none';
    document.getElementById('oracleProgress').style.display = 'block';
    
    updateProgress(10, '正在连接数据库...');
    
    fetch('/api/oracle/inspect', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify(formData)
    })
    .then(response => {
        updateProgress(50, '正在执行查询...');
        return response.json();
    })
    .then(data => {
        updateProgress(75, '正在生成报告...');
        
        if (data.status === 'success') {
            setTimeout(() => {
                displayCheckResult(data);
            }, 500);
        } else {
            showCheckError(data.message || '检查失败');
        }
    })
    .catch(error => {
        console.error('错误:', error);
        showCheckError('网络请求失败: ' + error.message);
    });
}

// ======================== 进度更新 ========================

function updateProgress(percentage, text) {
    const progressFill = document.getElementById('progressFill');
    const progressText = document.getElementById('progressText');
    const progressPercent = document.getElementById('progressPercent');
    
    progressFill.style.width = percentage + '%';
    progressText.textContent = text;
    progressPercent.textContent = percentage + '%';
}

// ======================== 显示结果 ========================

function displayCheckResult(data) {
    currentCheckResult = data;
    currentReportName = data.report.name;
    
    const stats = data.stats;
    
    // 确定健康状态样式
    const statusCard = document.getElementById('statusCard');
    statusCard.className = 'status-card status-' + stats.health_status;
    
    // 更新状态信息
    document.getElementById('statusTitle').textContent = getStatusTitle(stats.health_status);
    document.getElementById('statusDesc').textContent = stats.health_desc;
    
    // 更新统计信息
    document.getElementById('stat_tablespace').textContent = stats.tablespace_count || 0;
    document.getElementById('stat_alarm').textContent = stats.alarm_count || 0;
    document.getElementById('stat_tables').textContent = (stats.top_tables ? stats.top_tables.length : 0);
    
    // 显示告警列表
    if (stats.alarms && stats.alarms.length > 0) {
        const alarmsList = document.getElementById('alarmsList');
        const alarmsItems = document.getElementById('alarmsItems');
        alarmsItems.innerHTML = '';
        
        stats.alarms.forEach(alarm => {
            const li = document.createElement('li');
            li.textContent = alarm.title + ': ' + alarm.message;
            alarmsItems.appendChild(li);
        });
        
        alarmsList.style.display = 'block';
    } else {
        document.getElementById('alarmsList').style.display = 'none';
    }
    
    // 显示结果区域
    document.getElementById('oracleProgress').style.display = 'none';
    document.getElementById('oracleResult').style.display = 'block';
}

function getStatusTitle(status) {
    const titles = {
        'normal': '✓ 状态正常',
        'warning': '⚠️ 有告警',
        'critical': '🔴 严重告警',
        'error': '❌ 检查错误'
    };
    return titles[status] || '未知状态';
}

// ======================== 错误显示 ========================

function showCheckError(message) {
    document.getElementById('oracleProgress').style.display = 'none';
    document.getElementById('oracleResult').style.display = 'none';
    document.getElementById('oracleEmpty').style.display = 'flex';
    
    showError(message);
}

// ======================== 报告下载 ========================

function downloadOracleReport() {
    if (!currentReportName) {
        showError('报告名称不存在');
        return;
    }
    
    window.location.href = `/api/oracle/download-report/${currentReportName}`;
}

// ======================== 重置检查 ========================

function resetOracleCheck() {
    document.getElementById('oracleCheckForm').reset();
    document.getElementById('oracleResult').style.display = 'none';
    document.getElementById('oracleProgress').style.display = 'none';
    document.getElementById('oracleEmpty').style.display = 'flex';
    currentCheckResult = null;
    currentReportName = null;
}

// ======================== 表单数据收集 ========================

function getFormData() {
    return {
        host: document.getElementById('oracle_host').value,
        port: parseInt(document.getElementById('oracle_port').value),
        service_name: document.getElementById('oracle_service').value,
        username: document.getElementById('oracle_user').value,
        password: document.getElementById('oracle_pwd').value,
        mode: document.getElementById('oracle_mode').value,
        report_type: document.getElementById('oracle_report').value
    };
    
}

// ======================== SQL模板管理 ========================

function openOracleTemplateManager() {
    document.getElementById('templateManagerModal').style.display = 'flex';
    loadTemplateList();
}

function closeOracleTemplateManager() {
    document.getElementById('templateManagerModal').style.display = 'none';
}

function switchTemplateTab(tabName) {
    // 隐藏所有选项卡
    document.getElementById('templateListTab').style.display = 'none';
    document.getElementById('templateEditTab').style.display = 'none';
    document.getElementById('templateAddTab').style.display = 'none';
    
    // 移除所有active类
    document.querySelectorAll('.template-tabs .tab-btn').forEach(btn => {
        btn.classList.remove('active');
    });
    
    // 显示选择的选项卡
    if (tabName === 'list') {
        document.getElementById('templateListTab').style.display = 'block';
        document.querySelectorAll('.template-tabs .tab-btn')[0].classList.add('active');
        loadTemplateList();
    } else if (tabName === 'edit') {
        document.getElementById('templateEditTab').style.display = 'block';
        document.querySelectorAll('.template-tabs .tab-btn')[1].classList.add('active');
        loadTemplateSelectOptions();
    } else if (tabName === 'add') {
        document.getElementById('templateAddTab').style.display = 'block';
        document.querySelectorAll('.template-tabs .tab-btn')[2].classList.add('active');
    }
}

function loadTemplateList() {
    fetch('/api/oracle/templates')
        .then(response => response.json())
        .then(data => {
            if (data.code === 'SUCCESS') {
                displayTemplateList(data.data);
            } else {
                showError('加载模板失败');
            }
        })
        .catch(error => {
            console.error('错误:', error);
            showError('加载模板失败: ' + error.message);
        });
}

function displayTemplateList(templates) {
    const templateList = document.getElementById('templateList');
    templateList.innerHTML = '';
    
    templates.forEach(template => {
        const div = document.createElement('div');
        div.className = 'template-item';
        div.onclick = () => selectTemplate(template);
        
        div.innerHTML = `
            <div class="template-item-name">${template.name}</div>
            <p class="template-item-desc">${template.description}</p>
            <div class="template-item-key">${template.key}</div>
        `;
        
        templateList.appendChild(div);
    });
}

function loadTemplateSelectOptions() {
    fetch('/api/oracle/templates')
        .then(response => response.json())
        .then(data => {
            if (data.code === 'SUCCESS') {
                const select = document.getElementById('editTemplateSelect');
                select.innerHTML = '<option value="">-- 请选择 --</option>';
                
                data.data.forEach(template => {
                    const option = document.createElement('option');
                    option.value = template.key;
                    option.textContent = template.name;
                    select.appendChild(option);
                });
            }
        })
        .catch(error => console.error('错误:', error));
}

function loadTemplateForEdit() {
    const templateKey = document.getElementById('editTemplateSelect').value;
    if (!templateKey) {
        document.getElementById('editForm').style.display = 'none';
        return;
    }
    
    fetch(`/api/oracle/templates/${templateKey}`)
        .then(response => response.json())
        .then(data => {
            if (data.code === 'SUCCESS') {
                const template = data.data;
                document.getElementById('editName').value = template.name || '';
                document.getElementById('editSQL').value = template.sql || '';
                document.getElementById('editDescription').value = template.description || '';
                document.getElementById('editForm').style.display = 'block';
                document.getElementById('editForm').dataset.templateKey = templateKey;
            }
        })
        .catch(error => console.error('错误:', error));
}

function saveTemplateEdit() {
    const templateKey = document.getElementById('editForm').dataset.templateKey;
    const sql = document.getElementById('editSQL').value;
    const name = document.getElementById('editName').value;
    const description = document.getElementById('editDescription').value;
    
    if (!sql) {
        showError('SQL语句不能为空');
        return;
    }
    
    fetch(`/api/oracle/templates/${templateKey}`, {
        method: 'PUT',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify({
            sql: sql,
            name: name,
            description: description
        })
    })
    .then(response => response.json())
    .then(data => {
        if (data.code === 'TEMPLATE_UPDATED') {
            showSuccess('✓ 模板已更新');
            loadTemplateList();
            switchTemplateTab('list');
        } else {
            showError('✗ ' + (data.message || '更新失败'));
        }
    })
    .catch(error => {
        showError('保存失败: ' + error.message);
    });
}

function deleteTemplate() {
    const templateKey = document.getElementById('editForm').dataset.templateKey;
    
    if (!confirm('确定要删除此模板吗?')) {
        return;
    }
    
    fetch(`/api/oracle/templates/${templateKey}`, {
        method: 'DELETE'
    })
    .then(response => response.json())
    .then(data => {
        if (data.code === 'TEMPLATE_DELETED') {
            showSuccess('✓ 模板已删除');
            loadTemplateList();
            switchTemplateTab('list');
        } else {
            showError('✗ ' + (data.message || '删除失败'));
        }
    })
    .catch(error => {
        showError('删除失败: ' + error.message);
    });
}

function addNewTemplate() {
    const key = document.getElementById('addKey').value;
    const sql = document.getElementById('addSQL').value;
    const name = document.getElementById('addName').value;
    const description = document.getElementById('addDescription').value;
    
    if (!key || !sql || !name) {
        showError('请填写所有必要字段');
        return;
    }
    
    fetch('/api/oracle/templates', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify({
            key: key,
            sql: sql,
            name: name,
            description: description
        })
    })
    .then(response => response.json())
    .then(data => {
        if (data.code === 'TEMPLATE_ADDED') {
            showSuccess('✓ 模板已添加');
            document.getElementById('addKey').value = '';
            document.getElementById('addSQL').value = '';
            document.getElementById('addName').value = '';
            document.getElementById('addDescription').value = '';
            loadTemplateList();
            switchTemplateTab('list');
        } else {
            showError('✗ ' + (data.message || '添加失败'));
        }
    })
    .catch(error => {
        showError('添加失败: ' + error.message);
    });
}

function resetTemplates() {
    if (!confirm('确定要恢复所有模板为默认值吗? 这将覆盖所有自定义修改。')) {
        return;
    }
    
    fetch('/api/oracle/templates/reset', {
        method: 'POST'
    })
    .then(response => response.json())
    .then(data => {
        if (data.code === 'TEMPLATES_RESET') {
            showSuccess('✓ 所有模板已恢复为默认值');
            loadTemplateList();
            switchTemplateTab('list');
        } else {
            showError('✗ ' + (data.message || '恢复失败'));
        }
    })
    .catch(error => {
        showError('恢复失败: ' + error.message);
    });
}

function selectTemplate(template) {
    // 这可以用于显示模板详情或进行其他操作
    console.log('选中模板:', template);
}

// ======================== 消息提示 ========================

function showLoading(message) {
    // 这里可以集成现有的消息提示系统
    console.log('⏳ ' + message);
}

function showSuccess(message) {
    // 使用现有的通知系统显示成功消息
    if (window.showNotification) {
        window.showNotification(message, 'success');
    } else {
        alert(message);
    }
}

function showError(message) {
    // 使用现有的通知系统显示错误消息
    if (window.showNotification) {
        window.showNotification(message, 'error');
    } else {
        alert(message);
    }
}

// 监听ESC键关闭模态框
document.addEventListener('keydown', function(event) {
    if (event.key === 'Escape') {
        const modal = document.getElementById('templateManagerModal');
        if (modal && modal.style.display !== 'none') {
            closeOracleTemplateManager();
        }
    }
});

// 点击模态框外部关闭
document.addEventListener('click', function(event) {
    const modal = document.getElementById('templateManagerModal');
    if (modal && event.target === modal) {
        closeOracleTemplateManager();
    }
});
