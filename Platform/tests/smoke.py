"""Exercise local task access and real GPU inference."""
import io
import json
import sys
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from backend.app import app, initialize, process
import cv2

def main():
    initialize()
    video=ROOT/'tests/sample.mp4'
    source=Path('D:/BU/601/Datasets/UAV-benchmark-M/M1306')
    frames=sorted(source.glob('img*.jpg'))[:90]
    assert frames, 'Missing UAVDT sample'
    first=cv2.imread(str(frames[0]))
    h,w=first.shape[:2]
    writer=cv2.VideoWriter(str(video),cv2.VideoWriter_fourcc(*'mp4v'),30,(w,h))
    for path in frames:
        writer.write(cv2.imread(str(path)))
    writer.release()
    report=[]
    with app.test_client() as client:
        assert client.get('/api/tasks').status_code == 200
        assert client.get('/api/resources', headers={'Host': 'untrusted.example'}).status_code == 400
        assert client.post('/api/tasks', headers={'Origin': 'https://untrusted.example'}).status_code == 403
        assert client.post('/api/tasks',data=dict(model='yolo11s',tracker='bytetrack',file=(io.BytesIO(b'bad'),'invalid.mp4'))).status_code==400
        upload=client.post('/api/resources',data=dict(kind='tracker',name='Smoke upload — inert',file=(io.BytesIO(b'# never executed'),'tracker.py')))
        assert upload.status_code==200
        for tracker in ('bytetrack','ocsort'):
            with video.open('rb') as handle:
                response=client.post('/api/tasks',data=dict(name='UAVDT M1306 · '+tracker+' · 90帧验证',model='yolo11s',tracker=tracker,file=(handle,'sample.mp4')))
            assert response.status_code==201,response.json
            ident=response.json['id']
            process(ident)
            row=client.get('/api/tasks/'+ident).json
            assert row['status']=='completed' and row['frames']==90 and row['unique_count']>0,row
            out=ROOT/'data/results'/ident
            cap=cv2.VideoCapture(str(out/'result.mp4'))
            assert cap.isOpened() and int(cap.get(cv2.CAP_PROP_FRAME_COUNT))==90
            cap.release()
            assert client.get(f'/api/tasks/{ident}/files/result.mp4',headers={'Range':'bytes=0-1023'}).status_code==206
            assert client.get(f'/api/tasks/{ident}/files/summary.json').status_code==200
            report.append(dict(id=ident,tracker=tracker,stats=row['stats']))
        assert client.get('/api/resources').status_code == 200
    (ROOT/'tests/verification.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(report,ensure_ascii=False,indent=2))

if __name__=='__main__':
    main()
