"""Small training feasibility trial, never a benchmark or production model replacement."""
import csv
import json
import os
import shutil
import sys
from collections import defaultdict
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'vendor'))
os.environ['YOLO_CONFIG_DIR']=str(ROOT/'data/config')
os.environ['MPLCONFIGDIR']=str(ROOT/'data/config/matplotlib')

def main():
    import cv2
    from ultralytics import YOLO
    data=Path('D:/BU/601/Datasets')
    dest=ROOT/'data/training_smoke'
    attrs=sorted((data/'M_attr/train').glob('*_attr.txt'))
    if len(attrs)<2:
        raise RuntimeError('Need at least two source training sequences')
    manifest={}
    # Separate source sequences avoid adjacent-frame train/validation leakage.
    for split,attr,n in [('train',attrs[0],16),('val',attrs[1],8)]:
        sequence=attr.stem.removesuffix('_attr').strip()
        frames=sorted((data/'UAV-benchmark-M'/sequence).glob('img*.jpg'))[:n*10:10]
        annotations=defaultdict(list)
        with (data/'UAV-benchmark-MOTD_v1.0/GT'/f'{sequence}_gt_whole.txt').open() as f:
            for row in csv.reader(f):
                a=[float(v) for v in row]
                if int(a[6])==1 and int(a[8]) in (1,2,3):
                    annotations[int(a[0])].append(a)
        for folder in ('images','labels'):
            (dest/folder/split).mkdir(parents=True,exist_ok=True)
        for image in frames:
            h,w=cv2.imread(str(image)).shape[:2]
            shutil.copy2(image,dest/'images'/split/f'{sequence}_{image.name}')
            lines=[]
            for row in annotations[int(image.stem[3:])]:
                x,y,bw,bh=row[2:6]
                x1,y1=max(0,x),max(0,y)
                x2,y2=min(w,x+bw),min(h,y+bh)
                if x2>x1 and y2>y1:
                    lines.append(f'0 {(x1+x2)/2/w:.6f} {(y1+y2)/2/h:.6f} {(x2-x1)/w:.6f} {(y2-y1)/h:.6f}')
            (dest/'labels'/split/f'{sequence}_{image.stem}.txt').write_text('\n'.join(lines))
        manifest[split]=dict(sequence=sequence,frames=[p.name for p in frames])
    yaml=dest/'dataset.yaml'
    yaml.write_text(f'path: {dest.as_posix()}\ntrain: images/train\nval: images/val\nnames:\n  0: vehicle\n',encoding='utf-8')
    (dest/'manifest.json').write_text(json.dumps(manifest,indent=2))
    model=YOLO(str(ROOT/'models/yolo11s.pt'))
    model.train(data=str(yaml),epochs=1,imgsz=640,batch=2,device=0,workers=0,
                amp=False,pretrained=True,optimizer='AdamW',lr0=.0001,
                project=str(dest),name='trial',exist_ok=True,plots=False,
                save=True,seed=601,deterministic=True)
    (dest/'NOTE.txt').write_text('仅为训练管线可行性测试：16 帧训练、8 帧验证、1 epoch。不能证明精度提升，未替换平台默认预训练权重。\n'+json.dumps(manifest,ensure_ascii=False),encoding='utf-8')
    print('Training smoke trial completed. Original YOLO11s unchanged.')

if __name__=='__main__':
    main()
