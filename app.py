import os
import uuid
import threading
from flask import Flask, render_template, request, jsonify, send_file
from downloader import extract_info, download_video

app = Flask(__name__)

DOWNLOAD_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "downloads")
os.makedirs(DOWNLOAD_DIR, exist_ok=True)

# In-memory job status store
jobs = {}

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
        return jsonify({'error': f'Failed to fetch video info: {str(e)}'}), 500

@app.route('/api/download', methods=['POST'])
def start_download():
    data = request.get_json()
    url = data.get('url', '').strip()
    resolution = data.get('resolution', '1080p')
    
    if not url:
        return jsonify({'error': 'No YouTube URL provided.'}), 400
        
    job_id = str(uuid.uuid4())
    jobs[job_id] = {
        'status': 'starting',
        'percent': 0.0,
        'downloaded': '0 B',
        'total': '0 B',
        'speed': '0 B/s',
        'eta': 'Calculating...',
        'file_path': None,
        'error': None
    }

    def run_download_job():
        def progress_callback(p_data):
            status = p_data.get('status')
            if status == 'downloading':
                jobs[job_id].update({
                    'status': 'downloading',
                    'percent': p_data.get('percent', 0.0),
                    'downloaded': p_data.get('downloaded', '0 B'),
                    'total': p_data.get('total', '0 B'),
                    'speed': p_data.get('speed', 'N/A'),
                    'eta': p_data.get('eta', 'N/A')
                })
            elif status == 'merging':
                jobs[job_id].update({
                    'status': 'merging',
                    'percent': 99.0,
                    'message': p_data.get('message', 'Merging video and audio...')
                })
            elif status == 'completed':
                jobs[job_id].update({
                    'status': 'completed',
                    'percent': 100.0,
                    'file_path': p_data.get('file_path'),
                    'filename': p_data.get('filename')
                })
            elif status == 'error':
                jobs[job_id].update({
                    'status': 'error',
                    'error': p_data.get('error')
                })

        download_video(url, output_dir=DOWNLOAD_DIR, resolution=resolution, progress_callback=progress_callback)

    thread = threading.Thread(target=run_download_job, daemon=True)
    thread.start()

    return jsonify({'success': True, 'job_id': job_id})

@app.route('/api/status/<job_id>', methods=['GET'])
def get_status(job_id):
    job = jobs.get(job_id)
    if not job:
        return jsonify({'error': 'Job not found'}), 404
    return jsonify(job)

@app.route('/api/file/<job_id>', methods=['GET'])
def download_file(job_id):
    job = jobs.get(job_id)
    if not job or job.get('status') != 'completed':
        return jsonify({'error': 'File not ready or job not found'}), 400
        
    file_path = job.get('file_path')
    if not file_path or not os.path.exists(file_path):
        return jsonify({'error': 'File missing on server'}), 404

    return send_file(file_path, as_attachment=True, download_name=os.path.basename(file_path))

if __name__ == '__main__':
    print("Starting YouTube Full HD Downloader Web App at http://127.0.0.1:5000")
    app.run(host='0.0.0.0', port=5000, debug=True)
