"""Replay an OC-SORT scenario from cached detections, without detector inference."""
import argparse
import csv
import hashlib
import json
from pathlib import Path
from types import SimpleNamespace
import numpy as np
from PIL import Image
from analyze_failures import assign, xyxy
from run_ablation import metrics, score_cohort


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--project-root',type=Path,default=Path(__file__).resolve().parents[1])
    p.add_argument('--data-root',type=Path,default=Path('D:/BU/601/Datasets'))
    p.add_argument('--manifest',type=Path)
    p.add_argument('--scenario',default='S0_clean_control')
    p.add_argument('--use-byte',choices=['on','off'],default='off')
    p.add_argument('--fuse-score',choices=['on','off'],default='on')
    p.add_argument('--buffer',type=int,default=30)
    p.add_argument('--out',type=Path)
    a=p.parse_args(); root=a.project_root
    manifest=a.manifest or root/'results/tracking_scenarios/manifest.json'
    spec=json.loads(manifest.read_text()); scenario=next(s for s in spec['scenarios'] if s['name']==a.scenario)
    cachepath=manifest.parent/scenario['cache']
    fingerprint=hashlib.sha256(cachepath.read_bytes()).hexdigest()
    assert fingerprint==scenario.get('cache_sha256',spec['source_sha256']), 'Scenario cache changed'
    out=a.out or root/'results/scenario_runs'/a.scenario/f'byte_{a.use_byte}_fuse_{a.fuse_score}_buf{a.buffer}'
    out.mkdir(parents=True,exist_ok=True)
    import ultralytics
    from ultralytics.engine.results import Boxes
    from ultralytics.trackers.oc_sort import OCSORT
    from ultralytics.utils import YAML
    cfg=YAML.load(str(Path(ultralytics.__file__).parent/'cfg/trackers/ocsort.yaml'))
    cfg.update(use_byte=a.use_byte=='on',fuse_score=a.fuse_score=='on',track_buffer=a.buffer)
    tracker=OCSORT(SimpleNamespace(**cfg)); cache=np.load(cachepath)
    shape=Image.open(a.data_root/'UAV-benchmark-M'/spec['sequence']/'img000001.jpg').size[::-1]
    rows=[]
    for f in range(1,spec['frames']+1):
        for r in tracker.update(Boxes(cache[f'frame_{f}'],shape)):
            x1,y1,x2,y2,ident,score,cls=r[:7]
            rows.append([f,int(ident),float(x1),float(y1),float(x2-x1),float(y2-y1),float(score),int(cls)])
    with (out/'tracks.csv').open('w',newline='') as handle:
        writer=csv.writer(handle); writer.writerow(['frame','id','left','top','width','height','score','coco_class']); writer.writerows(rows)
    gtpath=a.data_root/'UAV-benchmark-MOTD_v1.0/GT'/f'{spec["sequence"]}_gt.txt'
    assert hashlib.sha256(gtpath.read_bytes()).hexdigest()==spec['gt_sha256'], 'GT changed'
    gt=np.loadtxt(gtpath,delimiter=',',ndmin=2)
    gt=gt[(gt[:,0]>=1)&(gt[:,0]<=spec['frames'])&(gt[:,6]==1)]
    gt=gt[np.lexsort((gt[:,1],gt[:,0]))]; tracks=np.asarray(rows).reshape(-1,8)
    ids=np.zeros(len(gt),dtype=int); high=np.zeros(len(gt),dtype=bool)
    for f in range(1,spec['frames']+1):
        ix=np.flatnonzero(gt[:,0]==f); t=tracks[tracks[:,0]==f]
        for i,j in assign(xyxy(gt[ix,2:6]),xyxy(t[:,2:6]),.5).items(): ids[ix[i]]=int(t[j,1])
        d=cache[f'frame_{f}']; d=d[d[:,4]>=.25]
        for i in assign(xyxy(gt[ix,2:6]),d[:,:4],.5): high[ix[i]]=True
    event={k:scenario[k] for k in ('gt_id','before','after')}
    event.update(event=1,evaluation_interval_frames=scenario['after']-scenario['before']-1)
    result={'scenario':scenario,'tracker_config':cfg,'input_sha256':fingerprint,'detector_inference':False,
            'replay_frames':[1,spec['frames']],'global_diagnostic_metrics':metrics(gt,ids,high),
            'target_event':score_cohort(gt,ids,[event],a.scenario)[0],
            'warning':'Synthetic observation gaps and anchor-selected stress cases are not natural occlusion recovery benchmarks.'}
    (out/'summary.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
    print(json.dumps({'scenario':a.scenario,'event':result['target_event'],'out':str(out)},indent=2))


if __name__=='__main__': main()
