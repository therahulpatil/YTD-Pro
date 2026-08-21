import os
import time
import uuid
import zipfile
import threading
from concurrent.futures import ThreadPoolExecutor
from typing import Dict, List, Optional
from downloader import download_video

class QueueItem:
    def __init__(self, job_id: str, url: str, resolution: str = "1080p", title: str = None, 
                 thumbnail: str = None, duration: str = None, batch_id: str = None):
        self.job_id = job_id
        self.url = url
        self.resolution = resolution
        self.title = title or "Fetching details..."
        self.thumbnail = thumbnail
        self.duration = duration
        self.batch_id = batch_id
        
        self.status = "queued"  # queued, downloading, merging, completed, paused, canceled, error
        self.percent = 0.0
        self.downloaded = "0 B"
        self.total = "0 B"
        self.speed = "0 B/s"
        self.eta = "Waiting..."
        self.file_path = None
        self.error = None
        self.created_at = time.time()
        
        self.cancel_event = threading.Event()
        self.pause_event = threading.Event()

    def to_dict(self):
        return {
            'job_id': self.job_id,
            'url': self.url,
            'resolution': self.resolution,
            'title': self.title,
            'thumbnail': self.thumbnail,
            'duration': self.duration,
            'batch_id': self.batch_id,
            'status': self.status,
            'percent': self.percent,
            'downloaded': self.downloaded,
            'total': self.total,
            'speed': self.speed,
            'eta': self.eta,
            'file_path': self.file_path,
            'filename': os.path.basename(self.file_path) if self.file_path else None,
            'error': self.error,
            'created_at': self.created_at
        }

class QueueManager:
    def __init__(self, download_dir: str, max_concurrent: int = 2):
        self.download_dir = download_dir
        self.max_concurrent = max_concurrent
        self.jobs: Dict[str, QueueItem] = {}
        self.batches: Dict[str, dict] = {}
        self.lock = threading.Lock()
        self.executor = ThreadPoolExecutor(max_workers=max_concurrent)

    def add_single_job(self, url: str, resolution: str = "1080p", title: str = None, 
                       thumbnail: str = None, duration: str = None, batch_id: str = None) -> QueueItem:
        with self.lock:
            job_id = str(uuid.uuid4())
            item = QueueItem(job_id, url, resolution, title, thumbnail, duration, batch_id)
            self.jobs[job_id] = item
            
            if batch_id and batch_id in self.batches:
                self.batches[batch_id]['job_ids'].append(job_id)
                self.batches[batch_id]['total_count'] += 1

        self.executor.submit(self._process_job, item)
        return item

    def add_batch_jobs(self, playlist_title: str, items: List[dict], resolution: str = "1080p") -> dict:
        batch_id = str(uuid.uuid4())
        with self.lock:
            self.batches[batch_id] = {
                'batch_id': batch_id,
                'title': playlist_title,
                'total_count': 0,
                'completed_count': 0,
                'job_ids': [],
                'created_at': time.time()
            }

        added_items = []
        for entry in items:
            url = entry.get('url') or f"https://www.youtube.com/watch?v={entry.get('id')}"
            title = entry.get('title')
            thumbnail = entry.get('thumbnail')
            duration = entry.get('duration')
            item = self.add_single_job(url, resolution=resolution, title=title, 
                                       thumbnail=thumbnail, duration=duration, batch_id=batch_id)
            added_items.append(item)

        return {
            'batch_id': batch_id,
            'title': playlist_title,
            'count': len(added_items)
        }

    def _process_job(self, item: QueueItem):
        if item.cancel_event.is_set():
            item.status = "canceled"
            return

        item.status = "downloading"

        def progress_callback(data):
            if item.cancel_event.is_set():
                raise Exception("Download canceled by user.")

            status = data.get('status')
            if status == 'downloading':
                item.percent = data.get('percent', 0.0)
                item.downloaded = data.get('downloaded', '0 B')
                item.total = data.get('total', '0 B')
                item.speed = data.get('speed', 'N/A')
                item.eta = data.get('eta', 'N/A')
            elif status == 'merging':
                item.status = "merging"
                item.percent = 99.0
            elif status == 'completed':
                item.status = "completed"
                item.percent = 100.0
                item.file_path = data.get('file_path')
                self._update_batch_status(item.batch_id)
            elif status == 'error':
                item.status = "error"
                item.error = data.get('error')

        try:
            download_video(item.url, output_dir=self.download_dir, 
                           resolution=item.resolution, progress_callback=progress_callback, 
                           cancel_event=item.cancel_event)
        except Exception as e:
            if item.cancel_event.is_set():
                item.status = "canceled"
            else:
                item.status = "error"
                item.error = str(e)

    def _update_batch_status(self, batch_id: Optional[str]):
        if not batch_id or batch_id not in self.batches:
            return
        with self.lock:
            batch = self.batches[batch_id]
            completed = sum(1 for jid in batch['job_ids'] if self.jobs.get(jid) and self.jobs[jid].status == 'completed')
            batch['completed_count'] = completed

    def cancel_job(self, job_id: str) -> bool:
        with self.lock:
            item = self.jobs.get(job_id)
            if item:
                item.cancel_event.set()
                item.status = "canceled"
                return True
        return False

    def clear_completed(self):
        with self.lock:
            to_remove = [jid for jid, item in self.jobs.items() if item.status in ('completed', 'canceled', 'error')]
            for jid in to_remove:
                del self.jobs[jid]

    def get_queue_state(self) -> dict:
        with self.lock:
            job_list = [item.to_dict() for item in self.jobs.values()]
            # Sort jobs by created time descending
            job_list.sort(key=lambda x: x['created_at'], reverse=True)
            batch_list = list(self.batches.values())
            return {
                'jobs': job_list,
                'batches': batch_list,
                'active_count': sum(1 for j in self.jobs.values() if j.status in ('downloading', 'merging')),
                'queued_count': sum(1 for j in self.jobs.values() if j.status == 'queued'),
                'completed_count': sum(1 for j in self.jobs.values() if j.status == 'completed')
            }

    def create_batch_zip(self, batch_id: str) -> Optional[str]:
        with self.lock:
            batch = self.batches.get(batch_id)
            if not batch:
                return None
            
            job_ids = batch['job_ids']
            files_to_zip = []
            for jid in job_ids:
                item = self.jobs.get(jid)
                if item and item.status == 'completed' and item.file_path and os.path.exists(item.file_path):
                    files_to_zip.append(item.file_path)

        if not files_to_zip:
            return None

        zip_filename = os.path.join(self.download_dir, f"Batch_{batch_id[:8]}.zip")
        with zipfile.ZipFile(zip_filename, 'w', zipfile.ZIP_DEFLATED) as zipf:
            for filepath in files_to_zip:
                zipf.write(filepath, arcname=os.path.basename(filepath))

        return zip_filename
