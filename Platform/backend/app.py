"""Local-only vehicle analysis API and task worker."""
import csv
import io
import json
import logging
import os
import queue
import threading
import time
import uuid
import sys
from collections import defaultdict, deque
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'vendor'))
for folder in ('data/uploads', 'data/results', 'data/trackers', 'data/logs', 'data/config', 'models'):
    (ROOT / folder).mkdir(parents=True, exist_ok=True)
os.environ['YOLO_CONFIG_DIR'] = str(ROOT / 'data/config')
os.environ['MPLCONFIGDIR'] = str(ROOT / 'data/config/matplotlib')
import pymysql
from .report_locale import render_report
from .traffic_analytics import CountingLine, analyze_csv
from flask import Flask, request, jsonify, send_file, send_from_directory

CONFIG = json.loads((ROOT / 'data/config/local.json').read_text())
app = Flask(__name__, static_folder=str(ROOT / 'frontend'), static_url_path='/static')
app.config.update(MAX_CONTENT_LENGTH=8 * 1024**3, TRUSTED_HOSTS=['127.0.0.1', 'localhost'])
logging.basicConfig(filename=ROOT / 'data/logs/platform.log', level=logging.INFO)
jobs = queue.Queue()

def db():
    return pymysql.connect(host='127.0.0.1', port=3307, user='platform',
        password=CONFIG['db_password'], database='vehicle_platform', charset='utf8mb4',
        init_command="SET time_zone='+00:00'",
        cursorclass=pymysql.cursors.DictCursor, autocommit=True)

def query(sql, args=(), one=False):
    with db() as conn, conn.cursor() as cur:
        cur.execute(sql, args)
        return cur.fetchone() if one else cur.fetchall()

def initialize():
    query('''CREATE TABLE IF NOT EXISTS resources (id VARCHAR(36) PRIMARY KEY, name VARCHAR(200), kind VARCHAR(20), path TEXT, ready BOOLEAN, created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)''')
    query('''CREATE TABLE IF NOT EXISTS tasks (id VARCHAR(36) PRIMARY KEY, name VARCHAR(200), model_id VARCHAR(36), tracker VARCHAR(30), status VARCHAR(20), progress FLOAT DEFAULT 0, frames INT DEFAULT 0, total_frames INT DEFAULT 0, unique_count INT DEFAULT 0, current_count INT DEFAULT 0, input_path TEXT, error TEXT, stats LONGTEXT, created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP, updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP)''')
    query("INSERT IGNORE INTO resources(id,name,kind,path,ready) VALUES('yolo11s','YOLO11s · 预训练','model','models/yolo11s.pt',1)")
    query("UPDATE tasks SET status='failed',error='服务停止导致任务中断，请重新创建任务' WHERE status IN ('queued','running','encoding')")

@app.before_request
def reject_cross_site_posts():
    if request.method == 'POST':
        origin = request.headers.get('Origin')
        if origin and origin != request.host_url.rstrip('/'):
            return jsonify(error='不允许跨站请求'), 403

@app.errorhandler(413)
def large(_):
    return jsonify(error='文件超过 8GB 限制'), 413

@app.get('/')
def index():
    return send_from_directory(ROOT / 'frontend', 'index.html')

@app.get('/api/health')
def health():
    query('SELECT 1')
    return jsonify(status='ok', database='MariaDB / MySQL', local=True)

@app.get('/api/resources')
def resources():
    return jsonify(query('SELECT id,name,kind,ready,created_at FROM resources ORDER BY created_at'))

@app.post('/api/resources')
def upload_resource():
    file = request.files.get('file')
    kind = request.form.get('kind')
    if not file or kind not in ('model', 'tracker'):
        return jsonify(error='请选择文件和资源类型'), 400
    suffix = Path(file.filename).suffix.lower()
    if (kind == 'model' and suffix != '.pt') or (kind == 'tracker' and suffix not in ('.zip', '.py')):
        return jsonify(error='模型请上传 .pt；追踪器请上传 .zip 或 .py'), 400
    ident = str(uuid.uuid4())
    path = ('models/' if kind == 'model' else 'data/trackers/') + ident + suffix
    file.save(ROOT / path)
    # Upload is storage only. Tracker code is never imported automatically.
    query('INSERT INTO resources(id,name,kind,path,ready) VALUES(%s,%s,%s,%s,0)',
          (ident, (request.form.get('name') or file.filename)[:200], kind, path))
    return jsonify(ok=True, message='上传完成；模型会在任务中加载验证，Tracker 等待人工适配')

@app.get('/api/tasks')
def tasks():
    return jsonify(query('SELECT id,name,model_id,tracker,status,progress,frames,total_frames,unique_count,current_count,error,created_at FROM tasks ORDER BY created_at DESC'))

@app.get('/api/tasks/<ident>')
def detail(ident):
    row = query('SELECT * FROM tasks WHERE id=%s', (ident,), one=True)
    if not row:
        return jsonify(error='任务不存在'), 404
    row.pop('input_path', None)
    row['stats'] = json.loads(row['stats']) if row['stats'] else None
    return jsonify(row)

@app.post('/api/tasks')
def create_task():
    file = request.files.get('file')
    tracker = request.form.get('tracker')
    model = query("SELECT * FROM resources WHERE id=%s AND kind='model'", (request.form.get('model'),), one=True)
    if not file or Path(file.filename).suffix.lower() not in ('.mp4', '.avi', '.mov', '.mkv') or tracker not in ('bytetrack', 'ocsort', 'tracktrack') or not model:
        return jsonify(error='请上传视频并选择有效模型和追踪器'), 400
    line_text = request.form.get('counting_line', '').strip()
    try:
        line = CountingLine(*map(float, line_text.split(','))) if line_text else None
    except (ValueError, TypeError):
        return jsonify(error='计数线需要四个 0–1 坐标，且两个端点不能相同'), 400
    ident = str(uuid.uuid4())
    path = 'data/uploads/' + ident + Path(file.filename).suffix.lower()
    file.save(ROOT / path)
    import cv2
    cap = cv2.VideoCapture(str(ROOT / path))
    valid, _ = cap.read()
    cap.release()
    if not valid:
        (ROOT / path).unlink(missing_ok=True)
        return jsonify(error='视频无法解码，请使用可播放的视频文件'), 400
    if line is not None:
        (ROOT / path).with_suffix('.counting.json').write_text(json.dumps(vars(line)), encoding='utf-8')
    query('INSERT INTO tasks(id,name,model_id,tracker,status,input_path) VALUES(%s,%s,%s,%s,%s,%s)',
          (ident, (request.form.get('name') or Path(file.filename).stem)[:200], model['id'], tracker, 'queued', path))
    jobs.put(ident)
    return jsonify(id=ident), 201

@app.get('/api/tasks/<ident>/files/<filename>')
def output(ident, filename):
    row = query('SELECT status FROM tasks WHERE id=%s', (ident,), one=True)
    if not row or row['status'] != 'completed' or filename not in ('result.mp4', 'tracks.csv', 'tracks_standard.csv', 'summary.json', 'preview.jpg', 'traffic.json', 'trajectory_points.csv', 'trajectory_summary.csv'):
        return jsonify(error='结果尚不可用'), 404
    directory = ROOT / 'data/results' / ident
    attachment = request.args.get('download') == '1'
    if filename in ('summary.json', 'traffic.json'):
        report_path = directory / filename
        if report_path.is_file():
            report = json.loads(report_path.read_text(encoding='utf-8'))
            localized = render_report(report, filename, request.args.get('lang', 'en'))
            data = json.dumps(localized, ensure_ascii=False, indent=2).encode('utf-8')
            return send_file(io.BytesIO(data), mimetype='application/json',
                             as_attachment=attachment, download_name=filename)
    return send_from_directory(directory, filename, as_attachment=attachment, conditional=True)

def process(ident):
    import subprocess
    import cv2
    import numpy as np
    import torch
    import imageio_ffmpeg
    from ultralytics import YOLO
    from .tracking_pipeline import DETECTOR_DEFAULTS, TRACK_FIELDS, Tracker, detect, track_rows
    task = query('SELECT * FROM tasks WHERE id=%s', (ident,), one=True)
    resource = query('SELECT * FROM resources WHERE id=%s', (task['model_id'],), one=True)
    out = ROOT / 'data/results' / ident
    out.mkdir(exist_ok=True)
    query("UPDATE tasks SET status='running',error=NULL WHERE id=%s", (ident,))
    model = YOLO(str(ROOT / resource['path']), task='detect')
    if model.task != 'detect':
        raise ValueError('当前仅支持 YOLO 目标检测权重')
    names = model.names
    vehicles = [i for i, name in names.items() if str(name).lower() in ('car','bus','truck','motorcycle','motorbike','vehicle','van')]
    if not vehicles:
        raise ValueError('模型未包含受支持的车辆类别，请使用包含 car/bus/truck/vehicle 等类别的检测模型')
    query('UPDATE resources SET ready=1 WHERE id=%s', (resource['id'],))
    tracker = Tracker(task['tracker'])
    cap = cv2.VideoCapture(str(ROOT / task['input_path']))
    fps = cap.get(cv2.CAP_PROP_FPS)
    fps = fps if 0 < fps < 240 else 30
    total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    width, height = int(cap.get(3)), int(cap.get(4))
    line_path = (ROOT / task['input_path']).with_suffix('.counting.json')
    line = CountingLine(**json.loads(line_path.read_text(encoding='utf-8'))) if line_path.is_file() else None
    writer = cv2.VideoWriter(str(out / 'working.mp4'), cv2.VideoWriter_fourcc(*'mp4v'), fps, (width, height))
    if not writer.isOpened():
        cap.release()
        raise RuntimeError('无法创建输出视频')
    history = defaultdict(lambda: deque(maxlen=30))
    seen = {}
    count, current = 0, 0
    started = time.time()
    device = 0 if torch.cuda.is_available() else 'cpu'
    try:
        with (out / 'tracks.csv').open('w', newline='', encoding='utf-8') as handle, \
                (out / 'tracks_standard.csv').open('w', newline='', encoding='utf-8') as standard:
            csvout = csv.writer(handle)
            standard_csv = csv.writer(standard)
            standard_csv.writerow(TRACK_FIELDS)
            csvout.writerow(['frame','time_seconds','track_id','class','confidence','x1','y1','x2','y2'])
            while True:
                ok, frame = cap.read()
                if not ok:
                    break
                count += 1
                detections = detect(model, frame, vehicles, device)
                tracks = tracker.update(detections, frame)
                standard_csv.writerows(track_rows(tracker, tracks, detections, count, fps, names, task['tracker']))
                current = len(tracks)
                active = set()
                for track in tracks:
                    x1,y1,x2,y2,tid,score,category = track[:7]
                    tid, category = int(tid), int(category)
                    active.add(tid)
                    seen.setdefault(tid, names[category])
                    color = ((tid*67)%140+80, (tid*97)%140+80, (tid*37)%140+80)
                    history[tid].append((int((x1+x2)/2), int((y1+y2)/2)))
                    cv2.rectangle(frame, (int(x1),int(y1)), (int(x2),int(y2)), color, 2)
                    cv2.putText(frame, f'{names[category]} #{tid}', (int(x1),max(18,int(y1)-5)), cv2.FONT_HERSHEY_SIMPLEX,.5,color,1,cv2.LINE_AA)
                    if len(history[tid]) > 1:
                        cv2.polylines(frame, [np.array(history[tid],np.int32)], False,color,2)
                    csvout.writerow([count,round(count/fps,3),tid,names[category],round(float(score),4),float(x1),float(y1),float(x2),float(y2)])
                # Retain trajectory buffers for active tracks only; unique IDs remain in seen.
                for tid in list(history):
                    if tid not in active:
                        del history[tid]
                if line is not None:
                    x1, y1, x2, y2 = map(round, line.pixels(width, height))
                    cv2.arrowedLine(frame, (x1, y1), (x2, y2), (0, 220, 255), 2, tipLength=0.05)
                cv2.rectangle(frame,(0,0),(width,38),(39,53,51),-1)
                cv2.putText(frame,f'{task["tracker"]} | frame {count} | visible {current} | unique IDs {len(seen)}',(12,26),cv2.FONT_HERSHEY_SIMPLEX,.6,(230,240,235),1,cv2.LINE_AA)
                writer.write(frame)
                if count == 1 or count % 30 == 0:
                    cv2.imwrite(str(out / 'preview.jpg'), frame)
                    query("UPDATE tasks SET progress=%s,frames=%s,total_frames=%s,unique_count=%s,current_count=%s WHERE id=%s", (min(95,count/max(total,count)*95),count,total,len(seen),current,ident))
    finally:
        cap.release()
        writer.release()
    if count == 0:
        raise ValueError('视频没有可读取帧')
    query("UPDATE tasks SET status='encoding',progress=97 WHERE id=%s", (ident,))
    conversion = subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(),'-y','-i',str(out/'working.mp4'),'-an','-c:v','libx264','-preset','fast','-crf','21','-pix_fmt','yuv420p','-movflags','+faststart',str(out/'result.mp4')], capture_output=True, creationflags=0x08000000)
    if conversion.returncode:
        raise RuntimeError('结果视频转码失败：' + conversion.stderr.decode(errors='replace')[-1000:])
    (out/'working.mp4').unlink()
    counts = {name: list(seen.values()).count(name) for name in sorted(set(seen.values()))}
    stats = dict(unique_tracks=len(seen), classes=counts, frames=count, fps=fps, duration_seconds=count/fps,
                 processing_seconds=round(time.time()-started,2), device=torch.cuda.get_device_name(0) if device == 0 else 'CPU',
                 model=resource['name'], tracker=task['tracker'], standard_tracks=True,
                 detector_config={**DETECTOR_DEFAULTS, 'classes': vehicles}, tracker_config=tracker.config, note_key='summary.track_ids')
    if resource['id'] == 'yolo11s':
        stats['model'] = 'YOLO11s'
        stats['model_label_key'] = 'model.yolo11s'
    if line is not None:
        stats['traffic'] = analyze_csv(out / 'tracks_standard.csv', out, line, width, height, count / fps)
    (out/'summary.json').write_text(json.dumps(stats,ensure_ascii=False,indent=2),encoding='utf-8')
    query("UPDATE tasks SET status='completed',progress=100,frames=%s,total_frames=%s,unique_count=%s,current_count=%s,stats=%s WHERE id=%s", (count,count,len(seen),current,json.dumps(stats,ensure_ascii=False),ident))

def worker():
    while True:
        ident = jobs.get()
        try:
            process(ident)
        except Exception as exc:
            logging.exception('Task %s failed', ident)
            query("UPDATE tasks SET status='failed',error=%s WHERE id=%s", (str(exc)[:3000],ident))
        finally:
            jobs.task_done()

def serve():
    initialize()
    threading.Thread(target=worker, daemon=True).start()
    from waitress import serve as run
    run(app, host='127.0.0.1', port=8765, threads=8, max_request_body_size=8*1024**3)

if __name__ == '__main__':
    serve()
