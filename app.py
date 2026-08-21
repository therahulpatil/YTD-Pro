import os
from flask import Flask, render_template, request, jsonify, send_file
from utils import get_default_downloads_dir
from downloader import extract_info
from queue_manager import QueueManager

app = Flask(__name__)

DOWNLOAD_DIR = get_default_downloads_dir()
os.makedirs(DOWNLOAD_DIR, exist_ok=True)

# Initialize QueueManager with max 2 concurrent downloads
queue_mgr = QueueManager(download_dir=DOWNLOAD_DIR, max_concurrent=2)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/info', methods=['POST'])
def get_info():
    data = request.get_json()
    url = data.get('url', '').strip()
    
    if not url:
        return jsonify({'error': 'Please enter a valid YouTube URL.'}), 400
        
    try:
        info = extract_info(url)
        return jsonify({'success': True, 'info': info})
    except Exception as e:
        return jsonify({'error': f'Failed to fetch URL metadata: {str(e)}'}), 500

@app.route('/api/queue', methods=['GET'])
def get_queue():
    return jsonify(queue_mgr.get_queue_state())

@app.route('/api/queue/add', methods=['POST'])
def add_to_queue():
    data = request.get_json()
    mode = data.get('mode', 'single')  # 'single' or 'batch'
    resolution = data.get('resolution', '1080p')

    if mode == 'single':
        url = data.get('url', '').strip()
        title = data.get('title')
        thumbnail = data.get('thumbnail')
        duration = data.get('duration')
        
        if not url:
            return jsonify({'error': 'No URL provided.'}), 400
            
        job = queue_mgr.add_single_job(url, resolution=resolution, title=title, thumbnail=thumbnail, duration=duration)
        return jsonify({'success': True, 'job': job.to_dict()})

    elif mode == 'batch':
        playlist_title = data.get('playlist_title', 'YouTube Playlist Batch')
        items = data.get('items', [])
        
        if not items:
            return jsonify({'error': 'No items selected for batch download.'}), 400

        result = queue_mgr.add_batch_jobs(playlist_title, items, resolution=resolution)
        return jsonify({'success': True, 'batch': result})

    return jsonify({'error': 'Invalid add mode.'}), 400

@app.route('/api/queue/control', methods=['POST'])
def queue_control():
    data = request.get_json()
    action = data.get('action')
    job_id = data.get('job_id')

    if action == 'cancel' and job_id:
        success = queue_mgr.cancel_job(job_id)
        return jsonify({'success': success})
    elif action == 'clear':
        queue_mgr.clear_completed()
        return jsonify({'success': True})

    return jsonify({'error': 'Invalid action or missing parameters.'}), 400

@app.route('/api/file/<job_id>', methods=['GET'])
def download_file(job_id):
    job = queue_mgr.jobs.get(job_id)
    if not job or job.status != 'completed':
        return jsonify({'error': 'File not ready or job not found.'}), 400
        
    file_path = job.file_path
    if not file_path or not os.path.exists(file_path):
        return jsonify({'error': 'File missing on server.'}), 404

    return send_file(file_path, as_attachment=True, download_name=os.path.basename(file_path))

@app.route('/api/batch/<batch_id>/zip', methods=['GET'])
def download_batch_zip(batch_id):
    zip_path = queue_mgr.create_batch_zip(batch_id)
    if not zip_path or not os.path.exists(zip_path):
        return jsonify({'error': 'No completed files available to zip for this batch.'}), 404

    return send_file(zip_path, as_attachment=True, download_name=os.path.basename(zip_path))

if __name__ == '__main__':
    print("Starting YTD-Pro v2.0 Web Server at http://127.0.0.1:5000")
    app.run(host='0.0.0.0', port=5000, debug=True)
