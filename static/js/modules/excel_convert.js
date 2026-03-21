/**
 * ====================================================================
 * Excel 转 SQLite 模块 - 前端交互脚本
 * 功能：文件上传、Sheet 选择、进度显示、表单提交
 * ====================================================================
 */

/**
 * 页面加载时的初始化
 */
document.addEventListener('DOMContentLoaded', function() {
    // 隐藏进度条（初始状态）
    const progressBox = document.getElementById('progressBox');
    if (progressBox) {
        progressBox.style.display = 'none';
    }
    
    // 绑定文件选择事件
    bindFileUploadEvent();
    
    // 绑定表单提交事件
    bindFormSubmitEvent();
    
    // 绑定数据库文件名验证
    bindFileNameValidation();
});

/**
 * 绑定文件选择事件
 * 当用户选择 Excel 文件时，自动获取 sheet 列表
 */
function bindFileUploadEvent() {
    const excelFile = document.getElementById('excelFile');
    if (!excelFile) return;
    
    excelFile.addEventListener('change', async function() {
        const file = this.files[0];
        if (!file) return;
        
        // 校验文件格式 - 仅支持 .xlsx
        const ext = file.name.split('.').pop().toLowerCase();
        if (ext !== 'xlsx') {
            alert('仅支持 .xlsx 格式的 Excel 文件！');
            this.value = '';
            return;
        }
        
        // 获取 sheet 列表
        await fetchSheetNames(file);
    });
}

/**
 * 异步获取 Excel 文件的 sheet 列表
 * @param {File} file - 要解析的 Excel 文件对象
 */
async function fetchSheetNames(file) {
    const formData = new FormData();
    formData.append('excel_file', file);
    
    try {
        const res = await fetch('/get-sheet-names', {
            method: 'POST',
            body: formData
        });
        const data = await res.json();
        
        if (data.code === 0) {
            // 成功获取 sheet 列表
            updateSheetOptions(data.data);
        } else {
            // 获取失败
            alert(data.msg);
        }
    } catch (e) {
        // 网络错误
        alert('获取 sheet 列表失败：' + e.message);
    }
}

/**
 * 更新 sheet 下拉框选项
 * @param {Array} sheets - sheet 名称列表
 */
function updateSheetOptions(sheets) {
    const sheetGroup = document.getElementById('sheetGroup');
    const sheetSelect = document.getElementById('sheetSelect');
    const tableNameHint = document.getElementById('tableNameHint');
    
    if (!sheetSelect) return;
    
    // 生成 sheet 选项
    sheetSelect.innerHTML = '';
    sheets.forEach((sheet, idx) => {
        const option = document.createElement('option');
        option.value = sheet;
        option.textContent = sheet;
        sheetSelect.appendChild(option);
    });
    
    // 显示 sheet 选择框
    if (sheetGroup) {
        sheetGroup.style.display = 'block';
    }
    
    // 根据 sheet 数量显示表名冲突提示
    if (sheets.length > 1 && tableNameHint) {
        tableNameHint.style.display = 'block';
    } else if (tableNameHint) {
        tableNameHint.style.display = 'none';
    }
}

/**
 * 绑定表单提交事件
 * 使用 AJAX 提交以显示实时进度
 */
function bindFormSubmitEvent() {
    const form = document.getElementById('convertForm');
    if (!form) return;
    
    form.addEventListener('submit', async function(e) {
        e.preventDefault();
        
        // 收集表单数据
        const formData = new FormData(form);
        
        // 显示进度条
        const progressBox = document.getElementById('progressBox');
        const progress = document.getElementById('progress');
        const submitBtn = document.getElementById('submitBtn');
        
        if (progressBox) progressBox.style.display = 'block';
        if (progress) progress.value = 0;
        if (submitBtn) {
            submitBtn.disabled = true;
            submitBtn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> 转换中...';
        }
        
        // 记录开始时间
        const startTime = Date.now();
        let progressValue = 0;
        
        // 模拟进度条动画
        const progressTimer = setInterval(() => {
            const elapsed = Date.now() - startTime;
            
            // 前 500ms 快速增长，之后缓慢增长
            if (elapsed < 500) {
                progressValue = (elapsed / 500) * 50;
            } else {
                progressValue = 50 + ((elapsed - 500) / 500) * 45;
            }
            
            if (progress) {
                progress.value = Math.min(progressValue, 95);
            }
            
            // 检查是否应该停止进度条
            if (elapsed >= 1000 && progressValue >= 95) {
                clearInterval(progressTimer);
            }
        }, 50);
        
        try {
            // AJAX 提交表单
            const response = await fetch('/excel-to-sqlite', {
                method: 'POST',
                body: formData
            });
            
            const html = await response.text();
            
            // 等待进度条至少显示 1 秒
            const elapsed = Date.now() - startTime;
            if (elapsed < 1000) {
                await new Promise(resolve => setTimeout(resolve, 1000 - elapsed));
            }
            
            // 进度条完成
            if (progress) progress.value = 100;
            
            // 更新页面内容
            updatePageContent(html, form);
            
            // 隐藏进度条
            setTimeout(() => {
                if (progressBox) progressBox.style.display = 'none';
            }, 500);
            
        } catch (error) {
            console.error('转换失败：', error);
            alert('转换失败：' + error.message);
            if (progressBox) progressBox.style.display = 'none';
        } finally {
            // 恢复提交按钮
            if (submitBtn) {
                submitBtn.disabled = false;
                submitBtn.innerHTML = '<i class="fas fa-exchange-alt"></i> 开始转换';
            }
        }
    });
}

/**
 * 更新页面内容（提示消息、下载链接等）
 * @param {string} html - 返回的 HTML 内容
 * @param {HTMLElement} form - 表单元素
 */
function updatePageContent(html, form) {
    // 创建临时 DOM 用于解析返回的 HTML
    const tempDiv = document.createElement('div');
    tempDiv.innerHTML = html;
    
    // 更新提示消息
    const alerts = tempDiv.querySelectorAll('.alert');
    if (alerts.length > 0) {
        const alertContainer = form.parentElement;
        // 移除旧消息
        alertContainer.querySelectorAll('.alert').forEach(el => el.remove());
        // 插入新消息
        alerts.forEach(alert => {
            alertContainer.insertBefore(alert.cloneNode(true), form);
        });
    }
    
    // 更新下载链接
    const downloadBar = tempDiv.querySelector('.download-bar');
    if (downloadBar) {
        const container = form.parentElement;
        const existingDownloadBar = container.querySelector('.download-bar');
        if (existingDownloadBar) {
            existingDownloadBar.remove();
        }
        container.appendChild(downloadBar.cloneNode(true));
    }
}

/**
 * 绑定数据库文件名验证
 * 文件名必须以 .db 结尾
 */
function bindFileNameValidation() {
    const sqliteInput = document.querySelector('input[name="sqlite_file"]');
    if (!sqliteInput) return;
    
    sqliteInput.addEventListener('blur', function() {
        let val = this.value.trim();
        if (val && !val.endsWith('.db')) {
            this.value = val + '.db';
        }
    });
}
