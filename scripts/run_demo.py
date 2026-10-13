"""Cache vehicle detections once; run trackers on the identical detections."""
import argparse
import csv
import json
import os
import time
from collections import defaultdict, deque
from pathlib import Path
from types import SimpleNamespace

os.environ.setdefault('YOLO_CONFIG_DIR', str(Path(__file__).resolve().parents[1] / '.local' / 'ultralytics'))
os.environ.setdefault('MPLCONFIGDIR', str(Path(__file__).resolve().parents[1] / '.local' / 'matplotlib'))
Path(os.environ['YOLO_CONFIG_DIR']).mkdir(parents=True, exist_ok=True)
import cv2
import numpy as np
import torch
import ultralytics
from ultralytics import YOLO
from ultralytics.engine.results import Results
from ultralytics.trackers.byte_tracker import BYTETracker
from ultralytics.utils import YAML


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--data-root', type=Path, required=True)
    p.add_argument('--sequence', default='M1306')
    p.add_argument('--frames', type=int, default=600)
    p.add_argument('--model', default='models/yolo11s.pt')
    p.add_argument('--imgsz', type=int, default=960)
    p.add_argument('--out', type=Path, default=Path('results/demo'))
    args = p.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    paths = sorted((args.data_root / 'UAV-benchmark-M' / args.sequence).glob('img*.jpg'))[:args.frames]
    if not paths:
        raise ValueError('No input frames')
    model_path = Path(args.model)
    model_path.parent.mkdir(parents=True, exist_ok=True)
    model = YOLO(str(model_path))
    if not torch.cuda.is_available():
        raise RuntimeError('CUDA unavailable: verify GPU PyTorch installation')
    cached = []
    start = time.perf_counter()
    for index, path in enumerate(paths):
        result = model.predict(str(path), imgsz=args.imgsz, conf=0.1, iou=0.7,
                               classes=[2, 5, 7], device=0, verbose=False)[0]
        cached.append(result.boxes.data.cpu().numpy())
        if (index + 1) % 100 == 0:
            print(f'Detection {index + 1}/{len(paths)}', flush=True)
    detection_seconds = time.perf_counter() - start
    np.savez_compressed(args.out / 'detections.npz', **{f'frame_{i+1}': a for i, a in enumerate(cached)})
    config_root = Path(ultralytics.__file__).parent / 'cfg' / 'trackers'
    methods = [('bytetrack', BYTETracker)]
    try:
        from ultralytics.trackers.oc_sort import OCSORT
        methods.append(('ocsort', OCSORT))
    except ImportError as error:
        print(f'OC-SORT not available in this installation: {error}', flush=True)
    summary = {'sequence': args.sequence, 'frames': len(paths), 'fps': 30,
               'model': str(model_path), 'imgsz': args.imgsz, 'conf': 0.1,
               'classes': ['car', 'bus', 'truck'], 'detection_seconds': detection_seconds,
               'detection_fps': len(paths) / detection_seconds,
               'gpu': torch.cuda.get_device_name(0), 'torch': torch.__version__,
               'ultralytics': ultralytics.__version__, 'trackers': {},
               'limitations': 'Pretrained detector, no UAVDT fine-tuning. ByteTrack is a preliminary demo, not the planned SORT baseline. No IDF1/HOTA or recovery claim.'}
    for name, cls in methods:
        config = YAML.load(str(config_root / (name + '.yaml')))
        tracker = cls(SimpleNamespace(**config))
        history = defaultdict(lambda: deque(maxlen=30))
        writer = None
        unique = set()
        rows = []
        started = time.perf_counter()
        for index, (path, boxes) in enumerate(zip(paths, cached)):
            frame = cv2.imread(str(path))
            if frame is None:
                raise ValueError(f'Cannot decode {path}')
            if writer is None:
                h, w = frame.shape[:2]
                writer = cv2.VideoWriter(str(args.out / f'{name}.mp4'), cv2.VideoWriter_fourcc(*'mp4v'), 30, (w, h))
                if not writer.isOpened():
                    raise RuntimeError('Video writer failed')
            result = Results(frame, str(path), model.names, boxes=boxes)
            tracks = tracker.update(result.boxes.cpu().numpy(), frame)
            for track in tracks:
                x1, y1, x2, y2, ident, score, category = track[:7]
                ident = int(ident)
                unique.add(ident)
                color = ((ident*67)%190+65, (ident*97)%190+65, (ident*37)%190+65)
                history[ident].append((int((x1+x2)/2), int((y1+y2)/2)))
                cv2.rectangle(frame, (int(x1), int(y1)), (int(x2), int(y2)), color, 2)
                cv2.putText(frame, f'ID {ident}', (int(x1), max(20, int(y1)-5)), cv2.FONT_HERSHEY_SIMPLEX, .5, color, 2)
                if len(history[ident]) > 1:
                    cv2.polylines(frame, [np.array(history[ident], dtype=np.int32)], False, color, 2)
                rows.append([index+1, ident, float(x1), float(y1), float(x2-x1), float(y2-y1), float(score), int(category)])
            cv2.rectangle(frame, (0, 0), (frame.shape[1], 35), (25,25,25), -1)
            cv2.putText(frame, f'{args.sequence} | Pretrained YOLO11s + {name} | frame {index+1} | demo, not benchmark',
                        (10,24), cv2.FONT_HERSHEY_SIMPLEX, .55, (255,255,255), 1)
            writer.write(frame)
            if index in [51, 66, 81, 299]:
                cv2.imwrite(str(args.out / f'{name}_frame_{index+1:06d}.jpg'), frame)
        writer.release()
        with (args.out / f'{name}_tracks.csv').open('w', newline='') as handle:
            csv.writer(handle).writerows([['frame','id','left','top','width','height','score','coco_class']] + rows)
        summary['trackers'][name] = {'unique_predicted_ids': len(unique), 'track_rows': len(rows),
                                     'tracking_render_seconds': time.perf_counter()-started}
        print(f'{name}: {len(unique)} unique predicted IDs (not a vehicle count)', flush=True)
    (args.out / 'summary.json').write_text(json.dumps(summary, indent=2), encoding='utf-8')
    print(json.dumps(summary, indent=2), flush=True)


if __name__ == '__main__':
    main()
