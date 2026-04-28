/**
 * ====================================================================
 * ARP 信息解析模块 - 前端交互脚本
 * 功能：数据来源切换、表单验证、结果复制
 * ====================================================================
 */

/**
 * 页面加载时的初始化
 */
document.addEventListener('DOMContentLoaded', function() {
    // 绑定数据来源切换事件
    bindModeChange();

    // 绑定复制按钮事件
    bindCopyButtonsEvent();
});

/**
 * 绑定输入模式切换事件
 */
function bindModeChange() {
    const modeBtns = document.querySelectorAll('.mode-btn');
    modeBtns.forEach(btn => {
        btn.addEventListener('click', function() {
            const mode = this.getAttribute('data-mode');

            // 更新按钮状态
            modeBtns.forEach(b => b.classList.remove('active'));
            this.classList.add('active');

            // 切换表单显示
            const textForm = document.getElementById('textForm');
            const fileForm = document.getElementById('fileForm');

            if (mode === 'text') {
                textForm.style.display = 'block';
                fileForm.style.display = 'none';
            } else {
                textForm.style.display = 'none';
                fileForm.style.display = 'block';
            }
        });
    });
}

/**
 * 绑定复制按钮事件
 */
function bindCopyButtonsEvent() {
    const copyBtn = document.getElementById('copyBtn');
    if (copyBtn) {
        copyBtn.addEventListener('click', function() {
            const success = copyTableData('result-table');
            if (success) {
                const originText = this.innerHTML;
                this.innerHTML = '<i class="fas fa-check"></i> 已复制';
                setTimeout(() => {
                    this.innerHTML = originText;
                }, 2000);
            } else {
                alert('复制失败，请手动复制');
            }
        });
    }
}

/**
 * 复制表格数据到剪贴板
 * @param {string} tableId - 表格ID
 * @returns {boolean} 是否成功
 */
function copyTableData(tableId) {
    const table = document.getElementById(tableId);
    if (!table) return false;

    const lines = [];
    const headerCells = table.querySelectorAll('thead th');
    if (headerCells.length) {
        const headerRow = Array.from(headerCells).map(th => th.textContent.trim());
        lines.push(headerRow.join('\t'));
    }

    const rows = table.querySelectorAll('tbody tr');
    rows.forEach(tr => {
        const cells = Array.from(tr.querySelectorAll('td')).map(td => td.textContent.trim());
        lines.push(cells.join('\t'));
    });

    const clipboardText = lines.join('\n');

    if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(clipboardText).catch(err => {
            console.warn('Clipboard API复制失败：', err);
        });
        return true;
    }

    const tmpTextarea = document.createElement('textarea');
    tmpTextarea.value = clipboardText;
    tmpTextarea.style.position = 'fixed';
    tmpTextarea.style.left = '-9999px';
    document.body.appendChild(tmpTextarea);
    tmpTextarea.select();

    try {
        const successful = document.execCommand('copy');
        document.body.removeChild(tmpTextarea);
        return successful;
    } catch (err) {
        document.body.removeChild(tmpTextarea);
        return false;
    }
}