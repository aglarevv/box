/**
 * ====================================================================
 * 批量 Ping 模块 - 前端交互脚本
 * 功能：文件上传/直接输入、IP 提取、进度显示、结果展示、复制导出
 * ====================================================================
 */

/**
 * 页面加载时的初始化
 */
document.addEventListener('DOMContentLoaded', function() {
    // 绑定输入模式切换事件
    bindInputModeSwitchEvent();
    
    // 绑定表单提交事件
    bindFormSubmitEvent();
    
    // 绑定复制按钮事件
    bindCopyButtonsEvent();
});

/**
 * 绑定输入模式切换事件
 * 用户可在"上传文件"和"直接输入"之间切换
 */
function bindInputModeSwitchEvent() {
    const tabs = document.querySelectorAll('.input-mode-tab');
    const contents = document.querySelectorAll('.input-mode-content');
    
    tabs.forEach(tab => {
        tab.addEventListener('click', function(e) {
            e.preventDefault();
            
            // 获取要切换到的模式
            const mode = this.dataset.mode;
            
            // 移除所有标签的激活状态
            tabs.forEach(t => t.classList.remove('active'));
            // 为当前标签添加激活状态
            this.classList.add('active');
            
            // 隐藏所有内容
            contents.forEach(content => content.classList.remove('active'));
            // 显示目标内容
            document.getElementById(mode + 'Mode').classList.add('active');
        });
    });
}

/**
 * 绑定表单提交事件
 * 当用户点击"开始 Ping"按钮时，上传数据并开始检测
 */
function bindFormSubmitEvent() {
    const form = document.getElementById('pingForm');
    if (!form) return;
    
    form.addEventListener('submit', async function(e) {
        e.preventDefault();
        
        const submitBtn = document.getElementById('submitBtn');
        const alertContainer = document.getElementById('alertContainer');
        const progressBox = document.getElementById('progressBox');
        
        // 获取当前激活的输入模式
        const activeTab = document.querySelector('.input-mode-tab.active');
        const inputMode = activeTab.dataset.mode;
        
        // ======================== 数据验证 ========================
        const formData = new FormData(form);
        let hasInput = false;
        
        if (inputMode === 'file') {
            const fileInput = document.getElementById('ipFile');
            if (!fileInput.files || fileInput.files.length === 0) {
                showAlert('请选择一个 IP 文件', 'error');
                return;
            }
            hasInput = true;
        } else if (inputMode === 'text') {
            const textInput = document.getElementById('ipText');
            const ipText = textInput.value.trim();
            if (!ipText) {
                showAlert('请输入 IP 地址', 'error');
                return;
            }
            // 将文本模式下的 IP 转为 form 数据
            formData.delete('ip_file');
            formData.append('ip_text', ipText);
            hasInput = true;
        }
        
        if (!hasInput) {
            showAlert('请选择输入方式', 'error');
            return;
        }
        
        // ======================== 禁用提交按钮 ========================
        if (submitBtn) {
            submitBtn.disabled = true;
            submitBtn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> 正在处理...';
        }
        
        try {
            // ======================== 步骤 1: 上传并提取 IP ========================
            // 先调用 API 上传文件或获取 IP 列表（此时不显示进度条）
            const uploadResponse = await fetch('/batch-ping-api', {
                method: 'POST',
                body: formData
            });
            
            if (!uploadResponse.ok) {
                throw new Error(`请求失败，状态码：${uploadResponse.status}`);
            }
            
            const uploadData = await uploadResponse.json();
            
            // 检查 API 响应
            if (uploadData.code !== 0) {
                throw new Error(uploadData.msg || '处理失败');
            }
            
            const ips = uploadData.ips;
            const timeout = uploadData.timeout;
            
            if (!ips || ips.length === 0) {
                throw new Error('未提取到有效的 IP 地址');
            }
            
            // ======================== 步骤 2: 成功后显示进度条并 Ping ========================
            // 只有在成功获取 IP 后才显示进度条
            if (progressBox) progressBox.style.display = 'block';
            
            // 隐藏之前的结果
            document.getElementById('resultsContainer').style.display = 'none';
            
            // 清空提示框
            if (alertContainer) alertContainer.innerHTML = '';
            
            // 开始 Ping 检测
            const result = await performPing(ips, timeout);
            
            // 显示结果
            displayResults(result);
            
        } catch (error) {
            console.error('错误：', error);
            // 不显示进度条（失败时）
            if (progressBox) progressBox.style.display = 'none';
            showAlert('处理失败：' + error.message, 'error');
        } finally {
            // 恢复提交按钮
            if (submitBtn) {
                submitBtn.disabled = false;
                submitBtn.innerHTML = '<i class="fas fa-play"></i> 开始 Ping';
            }
        }
    });
}

/**
 * 执行批量 Ping 检测
 * 返回一个 Promise，当所有 IP 检测完成时 resolve
 * @param {Array} ips - IP 地址列表
 * @param {number} timeout - Ping 超时时间（秒）
 * @returns {Promise} - 返回包含在线/离线 IP 的对象
 */
async function performPing(ips, timeout) {
    const onlineIps = [];
    const offlineIps = [];
    const total = ips.length;
    
    // 并发数设置为 10（避免过多并发导致系统负担）
    const concurrency = 10;
    
    // 分批处理 IP
    for (let i = 0; i < total; i += concurrency) {
        // 获取当前批次的 IP
        const batch = ips.slice(i, i + concurrency);
        
        // 并发 Ping 当前批次的所有 IP
        const promises = batch.map(ip => pingOneIP(ip, timeout));
        const results = await Promise.all(promises);
        
        // 处理结果
        results.forEach((isOnline, idx) => {
            if (isOnline) {
                onlineIps.push(batch[idx]);
            } else {
                offlineIps.push(batch[idx]);
            }
        });
        
        // 更新进度条
        const completed = i + batch.length;
        const percent = Math.round((completed / total) * 100);
        updateProgressDisplay(percent, total, onlineIps.length, offlineIps.length);
    }
    
    return { onlineIps, offlineIps };
}

/**
 * Ping 单个 IP 地址
 * @param {string} ip - 要检测的 IP 地址
 * @param {number} timeout - 超时时间（秒）
 * @returns {Promise<boolean>} - 是否在线
 */
async function pingOneIP(ip, timeout) {
    try {
        // 调用后端 API 进行 Ping 检测
        const response = await fetch('/ping-single', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ ip, timeout })
        });
        
        if (!response.ok) {
            return false;
        }
        
        const data = await response.json();
        return data.online === true;
        
    } catch (error) {
        console.warn(`Ping ${ip} 失败：${error.message}`);
        return false;
    }
}

/**
 * 更新进度条显示
 * @param {number} percent - 当前进度百分比
 * @param {number} total - 总 IP 数
 * @param {number} onlineCount - 已检测的在线 IP 数
 * @param {number} offlineCount - 已检测的离线 IP 数
 */
function updateProgressDisplay(percent, total, onlineCount, offlineCount) {
    const progress = document.getElementById('progress');
    const progressText = document.getElementById('progressText');
    const progressPercent = document.getElementById('progressPercent');
    const resultSummary = document.getElementById('resultSummary');
    
    if (progress) {
        progress.value = percent;
    }
    if (progressText) {
        progressText.textContent = `检测中... (${percent}%)`;
    }
    if (progressPercent) {
        progressPercent.textContent = `${percent}%`;
    }
    if (resultSummary) {
        const checked = onlineCount + offlineCount;
        resultSummary.innerHTML = `
            已检测 <span>${checked}</span> 个 · 
            在线 <span>${onlineCount}</span> 个 · 
            离线 <span>${offlineCount}</span> 个
        `;
    }
}

/**
 * 显示检测结果
 * @param {Object} result - 包含 onlineIps 和 offlineIps 的对象
 */
function displayResults(result) {
    const onlineIps = result.onlineIps;
    const offlineIps = result.offlineIps;
    
    // 更新 UI 显示
    document.getElementById('onlineCount').textContent = onlineIps.length;
    document.getElementById('offlineCount').textContent = offlineIps.length;
    
    document.getElementById('onlineIps').textContent = onlineIps.join('\n');
    document.getElementById('offlineIps').textContent = offlineIps.join('\n');
    
    // 显示结果容器
    const resultsContainer = document.getElementById('resultsContainer');
    if (resultsContainer) {
        resultsContainer.style.display = 'block';
    }
    
    // 显示下载按钮
    const downloadBtn = document.getElementById('downloadResultBtn');
    if (downloadBtn) {
        downloadBtn.style.display = 'inline-block';
        downloadBtn.onclick = (e) => downloadResults(e, onlineIps, offlineIps);
    }
    
    // 隐藏进度条
    const progressBox = document.getElementById('progressBox');
    if (progressBox) {
        setTimeout(() => {
            progressBox.style.display = 'none';
        }, 500);
    }
}

/**
 * 绑定复制按钮事件
 */
function bindCopyButtonsEvent() {
    const copyButtons = document.querySelectorAll('.btn-copy');
    copyButtons.forEach(btn => {
        btn.addEventListener('click', function() {
            const targetId = this.dataset.target;
            const textarea = document.getElementById(targetId);
            
            if (!textarea) return;
            
            // 选中文本
            textarea.select();
            
            // 复制到剪贴板
            try {
                document.execCommand('copy');
                // 显示复制成功提示
                const originText = this.innerHTML;
                this.innerHTML = '<i class="fas fa-check"></i> 已复制';
                setTimeout(() => {
                    this.innerHTML = originText;
                }, 2000);
            } catch (err) {
                alert('复制失败，请手动复制');
            }
        });
    });
}

/**
 * 显示提示消息
 * @param {string} message - 消息内容
 * @param {string} type - 消息类型 (success/error/info)
 */
function showAlert(message, type = 'info') {
    const alertContainer = document.getElementById('alertContainer');
    if (!alertContainer) return;
    
    // 创建提示元素
    const alert = document.createElement('div');
    alert.className = `alert alert-${type}`;
    
    let icon = '';
    if (type === 'success') {
        icon = '<i class="fas fa-check-circle"></i>';
    } else if (type === 'error') {
        icon = '<i class="fas fa-exclamation-circle"></i>';
    } else {
        icon = '<i class="fas fa-info-circle"></i>';
    }
    
    alert.innerHTML = `${icon}<span>${message}</span>`;
    
    // 插入并自动清除
    alertContainer.appendChild(alert);
    setTimeout(() => {
        alert.remove();
    }, 5000);
}

/**
 * 下载结果为文本文件
 * @param {Event} e - 点击事件
 * @param {Array} onlineIps - 在线 IP 列表
 * @param {Array} offlineIps - 离线 IP 列表
 */
function downloadResults(e, onlineIps, offlineIps) {
    e.preventDefault();
    
    // 生成文件内容
    const timestamp = new Date().toLocaleString();
    const content = `
批量 Ping 检测结果报告
生成时间：${timestamp}

========================================
总计：${onlineIps.length + offlineIps.length} 个 IP
在线：${onlineIps.length} 个
离线：${offlineIps.length} 个
========================================

【在线 IP】
${onlineIps.join('\n')}

【离线 IP】
${offlineIps.join('\n')}
    `.trim();
    
    // 创建下载链接
    const blob = new Blob([content], { type: 'text/plain;charset=utf-8' });
    const url = URL.createObjectURL(blob);
    const link = document.createElement('a');
    link.href = url;
    link.download = `ping_results_${Date.now()}.txt`;
    
    // 触发下载
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
    URL.revokeObjectURL(url);
}
