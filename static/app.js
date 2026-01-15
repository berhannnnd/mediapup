/**
 * MediaPup 🐶 - 前端交互逻辑
 */

// DOM Elements
const downloadForm = document.getElementById("download-form");
const urlInput = document.getElementById("url-input");
const downloadBtn = document.getElementById("download-btn");
const progressSection = document.getElementById("progress-section");
const progressStatus = document.getElementById("progress-status");
const progressPercent = document.getElementById("progress-percent");
const progressFill = document.getElementById("progress-fill");
const progressMessage = document.getElementById("progress-message");
const fileList = document.getElementById("file-list");
const refreshBtn = document.getElementById("refresh-btn");
const cancelBtn = document.getElementById("cancel-btn");

// State
let isDownloading = false;
let eventSource = null;
let currentTaskId = null;

// Initialize
document.addEventListener("DOMContentLoaded", () => {
  loadFileList();
});

// Event Listeners
downloadForm.addEventListener("submit", handleDownload);
refreshBtn.addEventListener("click", loadFileList);
cancelBtn.addEventListener("click", handleCancel);

/**
 * 处理下载请求
 */
async function handleDownload(e) {
  e.preventDefault();

  if (isDownloading) return;

  const url = urlInput.value.trim();
  if (!url) {
    showError("请输入视频链接");
    return;
  }

  try {
    isDownloading = true;
    updateButtonState(true);
    showProgress();

    // 发送下载请求
    const response = await fetch("/api/download", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ url }),
    });

    const data = await response.json();

    if (!response.ok) {
      throw new Error(data.error || "请求失败");
    }

    // 连接 SSE 获取进度
    currentTaskId = data.task_id;
    connectProgress(data.task_id);
  } catch (error) {
    showError(error.message);
    resetState();
  }
}

/**
 * 连接进度流
 */
function connectProgress(taskId) {
  if (eventSource) {
    eventSource.close();
  }

  eventSource = new EventSource(`/api/progress/${taskId}`);

  eventSource.onmessage = (event) => {
    const data = JSON.parse(event.data);

    if (data.error) {
      showError(data.error);
      closeProgress();
      return;
    }

    updateProgress(data);

    if (data.status === "done") {
      onDownloadComplete(data);
      closeProgress();
    } else if (data.status === "error") {
      showError(data.message);
      closeProgress();
    } else if (data.status === "cancelled") {
      progressMessage.textContent = "❌ 下载已取消";
      progressFill.style.background = "#f59e0b";
      closeProgress();
    }
  };

  eventSource.onerror = () => {
    showError("连接中断");
    closeProgress();
  };
}

/**
 * 更新进度显示
 */
function updateProgress(data) {
  progressStatus.textContent = getStatusText(data.status);
  progressPercent.textContent = `${Math.round(data.progress)}%`;
  progressFill.style.width = `${data.progress}%`;
  progressMessage.textContent = data.message || "";

  // 更新状态颜色
  if (data.status === "done") {
    progressFill.style.background = "linear-gradient(135deg, #10b981, #34d399)";
  } else if (data.status === "error") {
    progressFill.style.background = "#ef4444";
  }
}

/**
 * 获取状态文本
 */
function getStatusText(status) {
  const statusMap = {
    pending: "准备中",
    downloading: "下载中",
    processing: "处理中",
    done: "完成",
    error: "错误",
    cancelled: "已取消",
  };
  return statusMap[status] || status;
}

/**
 * 取消下载
 */
async function handleCancel() {
  if (!currentTaskId) return;
  
  cancelBtn.disabled = true;
  cancelBtn.textContent = "取消中...";
  
  try {
    const response = await fetch(`/api/cancel/${currentTaskId}`, {
      method: "POST",
    });
    
    if (!response.ok) {
      const data = await response.json();
      showError(data.error || "取消失败");
    }
  } catch (error) {
    showError("取消失败");
  } finally {
    cancelBtn.disabled = false;
    cancelBtn.textContent = "✕ 取消";
  }
}

/**
 * 下载完成处理
 */
function onDownloadComplete(data) {
  urlInput.value = "";
  loadFileList();

  // 显示成功动画
  setTimeout(() => {
    progressMessage.textContent = "✅ 下载完成！文件已保存到下载列表";
  }, 500);
}

/**
 * 加载文件列表
 */
async function loadFileList() {
  try {
    const response = await fetch("/api/files");
    const files = await response.json();

    renderFileList(files);
  } catch (error) {
    console.error("加载文件列表失败:", error);
  }
}

/**
 * 渲染文件列表
 */
function renderFileList(files) {
  if (files.length === 0) {
    fileList.innerHTML = `
            <div class="empty-state">
                <span class="empty-icon">📭</span>
                <p>暂无下载的视频</p>
            </div>
        `;
    return;
  }

  fileList.innerHTML = files
    .map(
      (file) => `
        <div class="file-item">
            <span class="file-icon">🎥</span>
            <div class="file-info">
                <div class="file-name" title="${escapeHtml(
                  file.name
                )}">${escapeHtml(file.name)}</div>
                <div class="file-size">${file.size}</div>
            </div>
            <div class="file-actions">
                <button class="btn-download" onclick="downloadFile('${escapeHtml(
                  file.name
                )}')">
                    下载
                </button>
                <button class="btn-delete" onclick="deleteFile('${escapeHtml(
                  file.name
                )}')">
                    删除
                </button>
            </div>
        </div>
    `
    )
    .join("");
}

/**
 * 下载文件
 */
function downloadFile(filename) {
  window.location.href = `/api/download-file/${encodeURIComponent(filename)}`;
}

/**
 * 删除文件
 */
async function deleteFile(filename) {
  if (!confirm(`确定要删除 "${filename}" 吗？`)) {
    return;
  }

  try {
    const response = await fetch(
      `/api/delete/${encodeURIComponent(filename)}`,
      {
        method: "DELETE",
      }
    );

    if (response.ok) {
      loadFileList();
    } else {
      const data = await response.json();
      showError(data.error || "删除失败");
    }
  } catch (error) {
    showError("删除失败");
  }
}

/**
 * 显示进度区域
 */
function showProgress() {
  progressSection.classList.remove("hidden");
  progressFill.style.width = "0%";
  progressFill.style.background = "var(--accent-gradient)";
  progressStatus.textContent = "准备中";
  progressPercent.textContent = "0%";
  progressMessage.textContent = "";
}

/**
 * 关闭进度连接
 */
function closeProgress() {
  if (eventSource) {
    eventSource.close();
    eventSource = null;
  }
  resetState();
}

/**
 * 重置状态
 */
function resetState() {
  isDownloading = false;
  updateButtonState(false);
}

/**
 * 更新按钮状态
 */
function updateButtonState(loading) {
  downloadBtn.disabled = loading;
  downloadBtn.querySelector(".btn-text").textContent = loading
    ? "下载中..."
    : "下载";
}

/**
 * 显示错误
 */
function showError(message) {
  progressSection.classList.remove("hidden");
  progressStatus.textContent = "错误";
  progressMessage.textContent = `❌ ${message}`;
  progressFill.style.background = "#ef4444";
}

/**
 * HTML转义
 */
function escapeHtml(text) {
  const div = document.createElement("div");
  div.textContent = text;
  return div.innerHTML;
}
