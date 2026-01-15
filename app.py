"""
TubeFetch - 视频下载器 Web 应用
支持 YouTube/Bilibili 视频下载，自动合并字幕
"""

import os
import uuid
import json
import threading
from pathlib import Path
from flask import Flask, render_template, request, jsonify, Response, send_file, stream_with_context
from downloader import VideoDownloader, DownloadProgress
from merger import VideoMerger

app = Flask(__name__)
app.config['SECRET_KEY'] = os.urandom(24)

# 下载目录
DOWNLOAD_DIR = Path(__file__).parent / "downloads"
DOWNLOAD_DIR.mkdir(exist_ok=True)

# 存储下载任务状态
tasks = {}
# 存储下载进程引用
processes = {}


@app.route('/')
def index():
    """主页"""
    return render_template('index.html')


@app.route('/api/download', methods=['POST'])
def start_download():
    """开始下载任务"""
    data = request.get_json()
    url = data.get('url', '').strip()
    
    if not url:
        return jsonify({'error': '请输入视频URL'}), 400
    
    # 验证URL格式
    if not any(domain in url for domain in ['youtube.com', 'youtu.be', 'bilibili.com', 'b23.tv']):
        return jsonify({'error': '仅支持 YouTube 和 Bilibili 视频'}), 400
    
    # 创建任务
    task_id = str(uuid.uuid4())[:8]
    tasks[task_id] = {
        'status': 'pending',
        'progress': 0,
        'message': '准备下载...',
        'url': url,
        'result': None,
        'cancelled': False
    }
    
    # 在后台线程执行下载
    thread = threading.Thread(target=download_task, args=(task_id, url))
    thread.daemon = True
    thread.start()
    
    return jsonify({'task_id': task_id})


def download_task(task_id: str, url: str):
    """后台下载任务"""
    downloader = VideoDownloader(str(DOWNLOAD_DIR))
    
    def on_progress(p: DownloadProgress):
        tasks[task_id].update({
            'status': p.status,
            'progress': p.progress,
            'message': p.message,
            'filename': p.filename
        })
    
    result = downloader.download(url, progress_callback=on_progress)
    
    if result.success:
        tasks[task_id].update({
            'status': 'done',
            'progress': 100,
            'message': '下载完成！',
            'result': {
                'title': result.title,
                'video': result.merged_path,
                'subtitles': result.subtitle_paths
            }
        })
    else:
        tasks[task_id].update({
            'status': 'error',
            'message': result.error or '下载失败'
        })


@app.route('/api/progress/<task_id>')
def get_progress(task_id):
    """SSE 实时进度推送"""
    def generate():
        while True:
            task = tasks.get(task_id)
            if not task:
                yield f"data: {json.dumps({'error': '任务不存在'})}\n\n"
                break
            
            yield f"data: {json.dumps(task)}\n\n"
            
            if task['status'] in ['done', 'error', 'cancelled']:
                break
            
            import time
            time.sleep(0.5)
    
    return Response(
        stream_with_context(generate()),
        mimetype='text/event-stream',
        headers={
            'Cache-Control': 'no-cache',
            'Connection': 'keep-alive'
        }
    )


@app.route('/api/cancel/<task_id>', methods=['POST'])
def cancel_download(task_id):
    """取消下载任务"""
    task = tasks.get(task_id)
    if not task:
        return jsonify({'error': '任务不存在'}), 404
    
    # 标记任务为取消
    task['cancelled'] = True
    task['status'] = 'cancelled'
    task['message'] = '下载已取消'
    
    # 终止下载进程
    process = processes.get(task_id)
    if process:
        try:
            process.terminate()
            process.wait(timeout=5)
        except:
            process.kill()
        del processes[task_id]
    
    # 删除未完成的文件
    if task.get('filename'):
        for file in DOWNLOAD_DIR.iterdir():
            if file.name.startswith(task['filename']):
                try:
                    file.unlink()
                except:
                    pass
    
    return jsonify({'success': True, 'message': '下载已取消'})

@app.route('/api/files')
def list_files():
    """获取已下载的文件列表"""
    files = []
    for file in DOWNLOAD_DIR.iterdir():
        if file.suffix.lower() in ['.mp4', '.mkv', '.webm']:
            stat = file.stat()
            files.append({
                'name': file.name,
                'size': format_size(stat.st_size),
                'size_bytes': stat.st_size,
                'modified': stat.st_mtime
            })
    
    # 按修改时间排序
    files.sort(key=lambda x: x['modified'], reverse=True)
    return jsonify(files)


@app.route('/api/download-file/<filename>')
def download_file(filename):
    """下载文件"""
    file_path = DOWNLOAD_DIR / filename
    if not file_path.exists():
        return jsonify({'error': '文件不存在'}), 404
    
    return send_file(
        file_path,
        as_attachment=True,
        download_name=filename
    )


@app.route('/api/delete/<filename>', methods=['DELETE'])
def delete_file(filename):
    """删除文件"""
    file_path = DOWNLOAD_DIR / filename
    if file_path.exists():
        file_path.unlink()
        return jsonify({'success': True})
    return jsonify({'error': '文件不存在'}), 404


def format_size(size_bytes: int) -> str:
    """格式化文件大小"""
    for unit in ['B', 'KB', 'MB', 'GB']:
        if size_bytes < 1024:
            return f"{size_bytes:.1f} {unit}"
        size_bytes /= 1024
    return f"{size_bytes:.1f} TB"


if __name__ == '__main__':
    print("=" * 50)
    print("🐶 MediaPup - 视频下载器")
    print("=" * 50)
    print(f"📂 下载目录: {DOWNLOAD_DIR}")
    print("🌐 打开浏览器访问: http://localhost:5700")
    print("=" * 50)
    app.run(host='0.0.0.0', port=5700, debug=True)
