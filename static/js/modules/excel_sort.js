/**
 * ====================================================================
 * Excel 排序模块 - 前端交互脚本
 * 功能：文件上传、Sheet 选择、列选择、排序方式切换、表单提交
 * ====================================================================
 */

/**
 * 页面加载时的初始化
 */
document.addEventListener('DOMContentLoaded', function() {
    // 绑定排序方式切换事件
    bindSortTypeChange();

    // 绑定文件选择事件
    bindFileUploadEvent();

    // 绑定粘贴内容事件
    bindPasteEvent();

    // 绑定表单提交事件
    bindFormSubmitEvent();

    // 绑定复制按钮事件
    bindCopyButtonsEvent();
});

/**
 * 绑定排序方式切换事件
 */
function bindSortTypeChange() {
    const radios = document.querySelectorAll('input[name="sort_type"]');
    radios.forEach(radio => {
        radio.addEventListener('change', function() {
            const sortType = this.value;
            const uploadSection = document.getElementById('uploadSection');
            const pasteSection = document.getElementById('pasteSection');

            if (sortType === 'upload') {
                uploadSection.style.display = 'block';
                pasteSection.style.display = 'none';
                // 清空粘贴内容
                document.getElementById('pastedData').value = '';
                // 隐藏列选择
                document.getElementById('columnGroup').style.display = 'none';
            } else {
                uploadSection.style.display = 'none';
                pasteSection.style.display = 'block';
                // 清空文件选择
                document.getElementById('excelFile').value = '';
                document.getElementById('sheetGroup').style.display = 'none';
                // 显示列选择（如果有数据）
                updateColumnSelection();
            }
        });
    });
}

/**
 * 绑定文件选择事件
 */
function bindFileUploadEvent() {
    const excelFile = document.getElementById('excelFile');
    if (!excelFile) return;

    excelFile.addEventListener('change', async function() {
        const file = this.files[0];
        if (!file) {
            document.getElementById('sheetGroup').style.display = 'none';
            document.getElementById('columnGroup').style.display = 'none';
            return;
        }

        // 校验文件格式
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
 */
async function fetchSheetNames(file) {
    const formData = new FormData();
    formData.append('excel_file', file);

    try {
        const res = await fetch('/get-sort-sheet-names', {
            method: 'POST',
            body: formData
        });
        const data = await res.json();

        if (data.code === 0) {
            updateSheetOptions(data.data);
        } else {
            alert(data.msg);
        }
    } catch (e) {
        alert('获取 sheet 列表失败：' + e.message);
    }
}

/**
 * 更新 sheet 下拉框选项
 */
function updateSheetOptions(sheets) {
    const sheetGroup = document.getElementById('sheetGroup');
    const sheetSelect = document.getElementById('sheetSelect');

    if (!sheetSelect) return;

    sheetSelect.innerHTML = '';
    sheets.forEach((sheet) => {
        const option = document.createElement('option');
        option.value = sheet;
        option.textContent = sheet;
        sheetSelect.appendChild(option);
    });

    sheetGroup.style.display = 'block';

    // 绑定 sheet 选择事件
    sheetSelect.addEventListener('change', function() {
        if (this.value) {
            updateColumnSelection();
        } else {
            document.getElementById('columnGroup').style.display = 'none';
        }
    });

    // 如果只有一个sheet，自动选择并更新列
    if (sheets.length === 1) {
        sheetSelect.value = sheets[0];
        updateColumnSelection();
    }
}

/**
 * 绑定粘贴内容事件
 */
function bindPasteEvent() {
    const pastedData = document.getElementById('pastedData');
    if (!pastedData) return;

    pastedData.addEventListener('input', function() {
        updateColumnSelection();
    });

    pastedData.addEventListener('paste', function() {
        setTimeout(updateColumnSelection, 100);
    });
}

/**
 * 更新列选择复选框
 */
function updateColumnSelection() {
    const sortType = document.querySelector('input[name="sort_type"]:checked').value;
    const columnGroup = document.getElementById('columnGroup');
    const columnCheckboxes = document.getElementById('columnCheckboxes');

    if (!columnCheckboxes) return;

    let headers = [];

    if (sortType === 'upload') {
        // 文件上传模式 - 从选中的 sheet 获取表头
        const sheetSelect = document.getElementById('sheetSelect');
        const file = document.getElementById('excelFile').files[0];

        if (!sheetSelect || !sheetSelect.value || !file) {
            columnGroup.style.display = 'none';
            return;
        }

        // 异步获取表头
        fetchHeaders(file, sheetSelect.value);
        return;
    } else {
        // 粘贴模式 - 从粘贴内容解析表头
        const pastedData = document.getElementById('pastedData').value.trim();
        if (!pastedData) {
            columnGroup.style.display = 'none';
            return;
        }

        const lines = pastedData.split('\n');
        if (lines.length > 0) {
            headers = lines[0].split('\t').map(h => h.trim());
        }
    }

    if (headers.length === 0) {
        columnGroup.style.display = 'none';
        return;
    }

    // 生成复选框
    generateColumnCheckboxes(headers);
}

/**
 * 异步获取 Excel 表头
 */
async function fetchHeaders(file, sheetName) {
    const formData = new FormData();
    formData.append('excel_file', file);
    formData.append('sheet_name', sheetName);

    try {
        const res = await fetch('/get-excel-headers', {
            method: 'POST',
            body: formData
        });
        const data = await res.json();

        if (data.code === 0) {
            generateColumnCheckboxes(data.data);
        } else {
            alert(data.msg);
        }
    } catch (e) {
        alert('获取表头失败：' + e.message);
    }
}

/**
 * 生成列选择复选框
 */
function generateColumnCheckboxes(headers) {
    const columnGroup = document.getElementById('columnGroup');
    const columnCheckboxes = document.getElementById('columnCheckboxes');

    columnCheckboxes.innerHTML = '';
    headers.forEach((header, index) => {
        const label = document.createElement('label');
        label.className = 'checkbox-label';

        const checkbox = document.createElement('input');
        checkbox.type = 'checkbox';
        checkbox.name = 'sort_columns';
        checkbox.value = index;

        const span = document.createElement('span');
        span.textContent = header || `列${index + 1}`;

        label.appendChild(checkbox);
        label.appendChild(span);
        columnCheckboxes.appendChild(label);
    });

    columnGroup.style.display = 'block';
}

/**
 * 绑定表单提交事件
 */
function bindFormSubmitEvent() {
    const form = document.getElementById('sortForm');
    if (!form) return;

    form.addEventListener('submit', async function(e) {
        e.preventDefault();

        const sortType = document.querySelector('input[name="sort_type"]:checked').value;
        const submitBtn = document.getElementById('submitBtn');

        // 验证表单
        if (sortType === 'upload') {
            const file = document.getElementById('excelFile').files[0];
            const sheet = document.getElementById('sheetSelect').value;

            if (!file) {
                alert('请选择 Excel 文件');
                return;
            }
            if (!sheet) {
                alert('请选择 Sheet');
                return;
            }
        } else {
            const pastedData = document.getElementById('pastedData').value.trim();
            if (!pastedData) {
                alert('请输入要排序的数据');
                return;
            }
        }

        // 检查是否选择了排序列
        const selectedColumns = document.querySelectorAll('input[name="sort_columns"]:checked');
        if (selectedColumns.length === 0) {
            alert('请至少选择一列进行排序');
            return;
        }

        // 禁用提交按钮
        submitBtn.disabled = true;
        submitBtn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> 排序中...';

        try {
            const formData = new FormData(form);
            const response = await fetch('/excel-sort', {
                method: 'POST',
                body: formData
            });

            const html = await response.text();
            updatePageContent(html, form);

        } catch (error) {
            console.error('排序失败：', error);
            alert('排序失败：' + error.message);
        } finally {
            submitBtn.disabled = false;
            submitBtn.innerHTML = '<i class="fas fa-sort"></i> 开始排序';
        }
    });
}

/**
 * 更新页面内容
 */
function updatePageContent(html, form) {
    // 创建临时 DOM 用于解析返回的 HTML
    const tempDiv = document.createElement('div');
    tempDiv.innerHTML = html;

    // 更新提示消息
    const alerts = tempDiv.querySelectorAll('.alert');
    if (alerts.length > 0) {
        const alertContainer = form.parentElement;
        alertContainer.querySelectorAll('.alert').forEach(el => el.remove());
        alerts.forEach(alert => {
            alertContainer.insertBefore(alert.cloneNode(true), form);
        });
    }

    // 更新结果区域
    const resultSection = tempDiv.querySelector('.result-section');
    if (resultSection) {
        const container = form.parentElement;
        const existingResult = container.querySelector('.result-section');
        if (existingResult) {
            existingResult.remove();
        }
        container.appendChild(resultSection.cloneNode(true));

        // 绑定结果操作事件
        bindResultActions();
    }
}

/**
 * 绑定结果操作事件
 */
function bindResultActions() {
    bindCopyButtonsEvent();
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
    if (!table) {
        return false;
    }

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
            console.warn('Clipboard API 复制失败：', err);
        });
        return true;
    }

    const ta = document.createElement('textarea');
    ta.value = clipboardText;
    ta.style.position = 'fixed';
    ta.style.left = '-9999px';
    document.body.appendChild(ta);
    ta.select();

    try {
        const successful = document.execCommand('copy');
        document.body.removeChild(ta);
        return successful;
    } catch (err) {
        document.body.removeChild(ta);
        return false;
    }
}