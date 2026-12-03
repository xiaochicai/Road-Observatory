"""Real HTTP upload -> background queue -> result download."""
import json
import sys
import time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
import requests

def main():
    http=requests.Session()
    url='http://127.0.0.1:8765'
    assert http.get(url+'/api/health',timeout=10).json()['status']=='ok'
    observed=[]
    with (ROOT/'tests/sample.mp4').open('rb') as file:
        r=http.post(url+'/api/tasks',data=dict(name='后台队列 · HTTP完整流程验证',model='yolo11s',tracker='ocsort'),files=dict(file=('sample.mp4',file,'video/mp4')),timeout=30)
    assert r.status_code==201,r.text
    ident=r.json()['id']
    deadline=time.monotonic()+180
    while time.monotonic()<deadline:
        task=http.get(url+'/api/tasks/'+ident,timeout=10).json()
        observed.append(task['status'])
        if task['status'] in ('completed','failed'):
            break
        time.sleep(.5)
    assert task['status']=='completed',task
    assert 'running' in observed,observed
    response=http.get(url+f'/api/tasks/{ident}/files/result.mp4',headers={'Range':'bytes=0-1023'},timeout=20)
    assert response.status_code==206 and len(response.content)==1024
    result=dict(id=ident,statuses=sorted(set(observed)),stats=task['stats'],range_download_status=response.status_code)
    (ROOT/'tests/network-verification.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(result,ensure_ascii=False,indent=2))

if __name__=='__main__':
    main()
