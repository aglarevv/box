/**
 * ====================================================================
 * 首页模块 - 前端交互脚本
 * 功能：分区标签切换、卡片显示/隐藏
 * ====================================================================
 */

/**
 * 页面加载时的初始化
 */
document.addEventListener('DOMContentLoaded', function() {
    // 绑定分区标签切换事件
    bindTabSwitchEvent();
});

/**
 * 绑定分区标签切换事件
 * 当用户点击分区标签时，切换对应的卡片显示
 */
function bindTabSwitchEvent() {
    const tabs = document.querySelectorAll('.function-tab:not(.function-tab-about)');
    const cardGroups = document.querySelectorAll('.function-cards');
    
    // 检查是否有标签元素
    if (tabs.length === 0) return;
    
    // 为每个标签添加点击事件
    tabs.forEach(tab => {
        tab.addEventListener('click', function() {
            // 移除所有标签的激活状态
            tabs.forEach(t => t.classList.remove('active'));
            // 为当前标签添加激活状态
            this.classList.add('active');
            
            // 获取要切换到的分区 ID
            const targetTab = this.dataset.tab;
            
            // 隐藏所有卡片组
            cardGroups.forEach(group => {
                group.classList.remove('active');
            });
            
            // 显示目标卡片组
            const targetGroup = document.getElementById(targetTab);
            if (targetGroup) {
                targetGroup.classList.add('active');
            }
        });
    });
}
