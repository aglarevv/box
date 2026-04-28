/**
 * ====================================================================
 * 端口信息解析模块 - 前端交互脚本
 * 功能：数据来源切换、表单验证、结果复制
 * ====================================================================
 */

/**
 * 页面加载时的初始化
 */
document.addEventListener('DOMContentLoaded', function() {
    // 初始化required属性（默认文本模式）
    const textInput = document.getElementById('textContent');
    const fileInput = document.getElementById('portFile');
    if (textInput) textInput.required = true;
    if (fileInput) fileInput.required = false;

    // 绑定数据来源切换事件
    bindSourceTypeChange();

    // 绑定复制按钮事件
    bindCopyButtonsEvent();
});

/**
 * 绑定数据来源切换事件
 */
function bindSourceTypeChange() {
    const radios = document.querySelectorAll('input[name="source_type"]');
    radios.forEach(radio => {
        radio.addEventListener('change', function() {
            const sourceType = this.value;
            const textSection = document.getElementById('textInputSection');
            const fileSection = document.getElementById('fileInputSection');

            if (sourceType === 'text') {
                textSection.style.display = 'block';
                fileSection.style.display = 'none';
                // 清空文件选择
                document.getElementById('portFile').value = '';
                // 设置required属性
                document.getElementById('textContent').required = true;
                document.getElementById('portFile').required = false;
            } else {
                textSection.style.display = 'none';
                fileSection.style.display = 'block';
                // 清空文本输入
                document.getElementById('textContent').value = '';
                // 设置required属性
                document.getElementById('textContent').required = false;
                document.getElementById('portFile').required = true;
            }
        });
    });
}

/**
 * 绑定复制按钮事件
 */
function bindCopyButtonsEvent() {
    const copyButtons = document.querySelectorAll('.btn-copy');
    copyButtons.forEach(btn => {
        btn.addEventListener('click', function() {
            const success = copyTableData();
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
    });
}

function copyTableData() {
    const table = document.querySelector('.result-table');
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