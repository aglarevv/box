// 新增：分区标签切换逻辑
const tabs = document.querySelectorAll('.function-tab:not(.function-tab-about)');
const cardGroups = document.querySelectorAll('.function-cards');

if (tabs.length > 0) {
    tabs.forEach(tab => {
        tab.addEventListener('click', () => {
            // 切换标签激活状态
            tabs.forEach(t => t.classList.remove('active'));
            tab.classList.add('active');
            
            // 切换卡片组显示
            const targetTab = tab.dataset.tab;
            cardGroups.forEach(group => {
                group.classList.remove('active');
                if (group.id === targetTab) {
                    group.classList.add('active');
                }
            });
        });
    });
}

// 原有表单逻辑 + 进度条优化
const form = document.getElementById('convertForm');
const progressBox = document.getElementById('progressBox');
const progress = document.getElementById('progress');
const submitBtn = document.getElementById('submitBtn');
const excelFile = document.getElementById('excelFile');
const sheetGroup = document.getElementById('sheetGroup');
const sheetSelect = document.getElementById('sheetSelect');
const tableNameHint = document.getElementById('tableNameHint');

let sheetCount = 0; // 记录sheet数量

// 初始化隐藏进度条
if (progressBox) progressBox.style.display = 'none';

// 监听文件选择，加载sheet列表（支持多sheet转换）
if (excelFile) {
    excelFile.addEventListener('change', async function() {
        const file = this.files[0];
        if (!file) return;
        
        // 校验文件格式 - 仅支持xlsx
        const ext = file.name.split('.').pop().toLowerCase();
        if (ext !== 'xlsx') {
            alert('仅支持.xlsx格式的Excel文件！');
            this.value = '';
            return;
        }
        
        // 构造FormData，上传文件获取sheet列表
        const formData = new FormData();
        formData.append('excel_file', file);
        
        try {
            const res = await fetch('/get-sheet-names', {
                method: 'POST',
                body: formData
            });
            const data = await res.json();
            if (data.code === 0) {
                // 记录sheet数量
                sheetCount = data.data.length;
                
                // 根据sheet数量显示/隐藏表名冲突提示
                if (sheetCount > 1) {
                    tableNameHint.style.display = 'block';
                } else {
                    tableNameHint.style.display = 'none';
                }
                
                // 只在获取新sheet列表时更新选项
                sheetSelect.innerHTML = '';
                // 添加sheet选项
                data.data.forEach((sheet, idx) => {
                    const option = document.createElement('option');
                    option.value = sheet;
                    option.textContent = sheet;
                    sheetSelect.appendChild(option);
                });
                // 显示sheet选择框
                sheetGroup.style.display = 'block';
            } else {
                alert(data.msg);
            }
        } catch (e) {
            alert('获取sheet列表失败：' + e.message);
        }
    });
}

// 表单提交：进度条至少显示1秒 + 保留表单数据
if (form) {
    form.onsubmit = async function(e) {
        e.preventDefault(); // 阻止默认表单提交
        
        // 获取表单数据
        const formData = new FormData(form);
        
        progressBox.style.display = 'block';
        progress.value = 0;
        submitBtn.disabled = true;
        submitBtn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> 转换中...';
        
        // 记录开始时间
        const startTime = Date.now();
        let progressValue = 0;
        
        // 模拟进度条动画
        const progressTimer = setInterval(() => {
            const elapsed = Date.now() - startTime;
            
            // 前500ms快速增长，之后缓慢增长
            if (elapsed < 500) {
                progressValue = (elapsed / 500) * 50;
            } else {
                progressValue = 50 + ((elapsed - 500) / 500) * 45;
            }
            
            progress.value = Math.min(progressValue, 95);
            
            // 保持进度条可见至少1秒
            if (elapsed >= 1000 && progressValue >= 95) {
                clearInterval(progressTimer);
            }
        }, 50);
        
        try {
            // 使用AJAX提交表单
            const response = await fetch('/excel-to-sqlite', {
                method: 'POST',
                body: formData
            });
            
            const html = await response.text();
            
            // 等待进度条至少显示1秒
            const elapsed = Date.now() - startTime;
            if (elapsed < 1000) {
                await new Promise(resolve => setTimeout(resolve, 1000 - elapsed));
            }
            
            // 进度条完成
            progress.value = 100;
            
            // 更新页面内容（刷新消息和下载链接）
            const tempDiv = document.createElement('div');
            tempDiv.innerHTML = html;
            
            // 提取消息
            const messagesDiv = tempDiv.querySelector('[data-messages]');
            if (messagesDiv) {
                const alertsContainer = document.querySelector('.function-container');
                if (alertsContainer) {
                    // 移除旧消息
                    alertsContainer.querySelectorAll('.alert').forEach(el => el.remove());
                    // 获取新消息HTML并插入
                    const alerts = tempDiv.querySelectorAll('.alert');
                    alerts.forEach(alert => {
                        alertsContainer.insertBefore(alert.cloneNode(true), alertsContainer.querySelector('form'));
                    });
                }
            }
            
            // 提取下载链接
            const downloadBar = tempDiv.querySelector('.download-bar');
            let existingDownloadBar = form.parentElement.querySelector('.download-bar');
            if (downloadBar) {
                if (existingDownloadBar) {
                    existingDownloadBar.remove();
                }
                form.parentElement.appendChild(downloadBar.cloneNode(true));
            }
            
            // 隐藏进度条
            setTimeout(() => {
                progressBox.style.display = 'none';
            }, 500);
            
        } catch (error) {
            console.error('转换失败：', error);
            alert('转换失败：' + error.message);
            progressBox.style.display = 'none';
        } finally {
            // 启用提交按钮
            submitBtn.disabled = false;
            submitBtn.innerHTML = '<i class="fas fa-exchange-alt"></i> 开始转换';
        }
        
        return false;
    }
}

// 表单验证：文件名必须以.db结尾（保留原有）
const sqliteInput = document.querySelector('input[name="sqlite_file"]');
if (sqliteInput) {
    sqliteInput.onblur = function() {
        const val = this.value.trim();
        if (val && !val.endsWith('.db')) {
            alert('SQLite文件名必须以.db结尾！');
            this.focus();
        }
    }
}
