/**
 * MediaPup 🐶 - 国际化 (i18n)
 */

const translations = {
  zh: {
    // Header
    tagline: "YouTube & Bilibili 视频下载器",
    
    // Form
    placeholder: "粘贴 YouTube 或 Bilibili 视频链接...",
    downloadBtn: "下载",
    downloadingBtn: "下载中...",
    
    // Progress
    preparing: "准备中",
    downloading: "下载中",
    processing: "处理中",
    done: "完成",
    error: "错误",
    cancelled: "已取消",
    cancelBtn: "✕ 取消",
    cancelling: "取消中...",
    downloadComplete: "✅ 下载完成！文件已保存到下载列表",
    downloadCancelled: "❌ 下载已取消",
    
    // Files
    filesTitle: "📂 已下载的视频",
    noFiles: "暂无下载的视频",
    download: "下载",
    delete: "删除",
    confirmDelete: "确定要删除",
    
    // Errors
    enterUrl: "请输入视频链接",
    onlySupport: "仅支持 YouTube 和 Bilibili 视频",
    connectionLost: "连接中断",
    deleteFailed: "删除失败",
    cancelFailed: "取消失败",
    
    // Footer
    poweredBy: "由 yt-dlp + ffmpeg 驱动",
  },
  
  en: {
    // Header
    tagline: "YouTube & Bilibili Video Downloader",
    
    // Form
    placeholder: "Paste YouTube or Bilibili video URL...",
    downloadBtn: "Download",
    downloadingBtn: "Downloading...",
    
    // Progress
    preparing: "Preparing",
    downloading: "Downloading",
    processing: "Processing",
    done: "Done",
    error: "Error",
    cancelled: "Cancelled",
    cancelBtn: "✕ Cancel",
    cancelling: "Cancelling...",
    downloadComplete: "✅ Download complete! File saved to list",
    downloadCancelled: "❌ Download cancelled",
    
    // Files
    filesTitle: "📂 Downloaded Videos",
    noFiles: "No downloaded videos",
    download: "Download",
    delete: "Delete",
    confirmDelete: "Delete",
    
    // Errors
    enterUrl: "Please enter a video URL",
    onlySupport: "Only YouTube and Bilibili videos are supported",
    connectionLost: "Connection lost",
    deleteFailed: "Delete failed",
    cancelFailed: "Cancel failed",
    
    // Footer
    poweredBy: "Powered by yt-dlp + ffmpeg",
  }
};

// 当前语言
let currentLang = localStorage.getItem('mediapup-lang') || 'zh';

/**
 * 获取翻译文本
 */
function t(key) {
  return translations[currentLang]?.[key] || translations.zh[key] || key;
}

/**
 * 切换语言
 */
function switchLanguage(lang) {
  currentLang = lang;
  localStorage.setItem('mediapup-lang', lang);
  updateUI();
}

/**
 * 更新界面文本
 */
function updateUI() {
  // 更新语言按钮状态
  document.querySelectorAll('.lang-btn').forEach(btn => {
    btn.classList.toggle('active', btn.dataset.lang === currentLang);
  });
  
  // 更新静态文本
  const tagline = document.querySelector('.tagline');
  if (tagline) tagline.textContent = t('tagline');
  
  const urlInput = document.getElementById('url-input');
  if (urlInput) urlInput.placeholder = t('placeholder');
  
  const btnText = document.querySelector('.btn-text');
  if (btnText && !isDownloading) btnText.textContent = t('downloadBtn');
  
  const filesTitle = document.querySelector('.section-header h2');
  if (filesTitle) filesTitle.textContent = t('filesTitle');
  
  const footer = document.querySelector('.footer p');
  if (footer) {
    footer.innerHTML = `${t('poweredBy')} | <a href="https://github.com/berhannnnd" target="_blank">GitHub</a>`;
  }
  
  // 重新渲染文件列表
  if (typeof loadFileList === 'function') {
    loadFileList();
  }
}

// 初始化语言
document.addEventListener('DOMContentLoaded', () => {
  updateUI();
});
