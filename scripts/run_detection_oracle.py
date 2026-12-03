"""GT-assisted observation interventions on the fixed M1306/600-frame demo.

GT IDs are used only for constructing/evaluating interventions, never as tracker input.
"""
import argparse
import csv
import hashlib
import json
from collections import Counter
from pathlib import Path
from types import SimpleNamespace
import numpy as np
from PIL import Image
from analyze_failures import assign, xyxy, save_csv
from run_ablation import metrics, score_cohort


def sha(path): return hashlib.sha256(path.read_bytes()).hexdigest()


def make_inputs(dets, gt_boxes, mode, gate=.3):
    """Return Nx6 [xyxy, score, class], and original GT-to-detection bindings."""
    original=np.asarray(dets,dtype=np.float32).reshape(-1,6)
    gt_boxes=np.asarray(gt_boxes,dtype=np.float32).reshape(-1,4)
    pairs=assign(gt_boxes,original[:,:4],gate)
    x=original.copy()
    if mode=='original': return x,pairs
    if mode=='ideal_gt':
        return np.column_stack([gt_boxes,np.full(len(gt_boxes),.99),np.full(len(gt_boxes),2)]).astype(np.float32),pairs
    for i,j in pairs.items():
        x[j,:4]=gt_boxes[i]
        if mode=='geometry_confidence': x[j,4]=.99
    if mode=='geometry_complete':
        missing=[i for i in range(len(gt_boxes)) if i not in pairs]
        added=np.column_stack([gt_boxes[missing],np.full(len(missing),.99),np.full(len(missing),2)]).astype(np.float32)
        x=np.concatenate([x,added])
    # Geometry-only correction changes neither slots nor score/class; no extra NMS.
    if mode=='geometry':
        assert x.shape==original.shape and np.array_equal(x[:,4:],original[:,4:])
        untouched=[j for j in range(len(x)) if j not in pairs.values()]
        assert np.array_equal(x[untouched],original[untouched])
    return x,pairs


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--project-root',type=Path,default=Path(__file__).resolve().parents[1])
    p.add_argument('--data-root',type=Path,default=Path('D:/BU/601/Datasets'))
    p.add_argument('--out',type=Path)
    a=p.parse_args(); root=a.project_root; out=a.out or root/'results/detection_oracle'
    out.mkdir(parents=True,exist_ok=True)
    demo=root/'results/demo'; meta=json.loads((demo/'summary.json').read_text())
    assert (meta['sequence'],meta['frames'])==('M1306',600)
    gtpath=a.data_root/'UAV-benchmark-MOTD_v1.0/GT/M1306_gt.txt'
    gt=np.loadtxt(gtpath,delimiter=',',ndmin=2)
    gt=gt[(gt[:,0]>=1)&(gt[:,0]<=600)&(gt[:,6]==1)]
    gt=gt[np.lexsort((gt[:,1],gt[:,0]))]
    assert len(set(map(tuple,gt[:,:2])))==len(gt)
    cachepath=demo/'detections.npz'; cache=np.load(cachepath)
    dets={f:cache[f'frame_{f}'] for f in range(1,601)}
    indices={f:np.flatnonzero(gt[:,0]==f) for f in range(1,601)}
    import ultralytics
    from ultralytics.engine.results import Boxes
    from ultralytics.trackers.oc_sort import OCSORT
    from ultralytics.utils import YAML
    cfg=YAML.load(str(Path(ultralytics.__file__).parent/'cfg/trackers/ocsort.yaml'))
    assert cfg['track_buffer']==30 and cfg['use_byte'] is False
    shape=Image.open(a.data_root/'UAV-benchmark-M/M1306/img000001.jpg').size[::-1]
    specifications=[('original','original',.3,'A 原始检测'),
                    ('geometry','geometry',.3,'B 只修正框坐标'),
                    ('ideal_gt','ideal_gt',.3,'C 理想GT观测'),
                    ('geometry_confidence','geometry_confidence',.3,'辅助：修框＋提高已有分数'),
                    ('geometry_complete','geometry_complete',.3,'辅助：修框＋补充缺失观测'),
                    ('geometry_gate05','geometry',.5,'敏感性：只修框，绑定IoU≥0.5')]
    files={'detection_cache':cachepath,'gt':gtpath,'original_ocsort':demo/'ocsort_tracks.csv',
           'fixed_detector_events':root/'results/ablation/fixed_detector_events.csv',
           'fixed_baseline_failure_events':root/'results/ablation/fixed_baseline_failure_events.csv'}
    protocol={'sequence':'M1306','frames':600,'gt_boxes':len(gt),'gt_ids':len(np.unique(gt[:,1])),
              'tracker_config':cfg,'ultralytics':ultralytics.__version__,
              'inputs_sha256':{k:sha(v) for k,v in files.items()},
              'implementation_sha256':{f:sha(Path(ultralytics.__file__).parent/'trackers'/f) for f in ('oc_sort.py','byte_tracker.py')},
              'evaluation_sha256':{f:sha(Path(__file__).parent/f) for f in ('analyze_failures.py','run_ablation.py')},
              'interventions':[{'key':k,'mode':m,'binding_iou':g,'label':label} for k,m,g,label in specifications],
              'binding':'Per-frame max-cardinality then max-IoU assignment, frozen from ORIGINAL detections, IoU>=0.3 (secondary geometry sensitivity uses 0.5). No temporal GT-ID assistance.',
              'geometry':'Replace only bound detection coordinates by GT coordinates; keep count/order/score/class and all unbound detections exactly; no NMS after repair; missing original slots stay missing.',
              'confidence_control':'Starting from geometry, set scores of bound detections to 0.99. Unbound detections unchanged; no new detections.',
              'completeness_control':'Starting from geometry, append 0.99-score GT boxes lacking original >=0.3 binding. Original scores, classes and unbound detections retained.',
              'ideal':'Only score=1 valid MOT GT boxes, score 0.99, class car for all. Removes unbound/duplicate detections, repairs geometry, confidence and completeness together. Not a single-factor missing-detection experiment.',
              'identity_leakage':'Only six box/score/class columns enter tracker; GT ID never enters tracker. All classes treated as vehicles. No GT interpolation during annotation gaps.',
              'evaluation':'Same diagnostic definitions and frozen 26/55 cohorts as prior ablation; per-frame matching at IoU0.3/0.5/0.7, primary0.5. Not official MOT metrics or deployable performance.'}
    (out/'protocol.json').write_text(json.dumps(protocol,indent=2),encoding='utf-8')
    cohorts={}
    for name in ('fixed_detector_events','fixed_baseline_failure_events'):
        with files[name].open(encoding='utf-8-sig') as handle:
            cohorts[name]=[{k:int(v) for k,v in r.items()} for r in csv.DictReader(handle)]
    cases=[{'event':1,'gt_id':4,'before':32,'after':114,'gap_frames':81},
           {'event':2,'gt_id':32,'before':331,'after':333,'gap_frames':1},
           {'event':3,'gt_id':53,'before':140,'after':184,'gap_frames':43}]
    inputs,bindings,stats={},[],[]
    # Build and freeze every input before running any tracker.
    for key,mode,gate,label in specifications:
        inputs[key]={}; bound=missing=low=0
        for f in range(1,601):
            boxes=xyxy(gt[indices[f],2:6]); x,pairs=make_inputs(dets[f],boxes,mode,gate)
            inputs[key][f]=x
            bound+=len(pairs); missing+=len(boxes)-len(pairs)
            low+=sum(dets[f][j,4]<.25 for j in pairs.values())
            if key=='geometry':
                for i,j in pairs.items():
                    bindings.append({'frame':f,'gt_id':int(gt[indices[f][i],1]),'detection_index':j,
                                     'original_score':float(dets[f][j,4])})
        np.savez_compressed(out/f'{key}_detections.npz',**{f'frame_{f}':x for f,x in inputs[key].items()})
        stats.append({'config':key,'label':label,'original_bound_gt':bound,'original_unbound_gt':missing,
                      'bound_below_high_threshold':int(low),'input_boxes':sum(len(x) for x in inputs[key].values())})
    save_csv(out/'geometry_bindings.csv',bindings); save_csv(out/'intervention_counts.csv',stats)
    runs=[]; all_ids={}; event_rows={k:[] for k in cohorts}; selected=[]
    for key,mode,gate,label in specifications:
        tr=OCSORT(SimpleNamespace(**cfg)); rows=[]
        for f in range(1,601):
            for r in tr.update(Boxes(inputs[key][f],shape)):
                x1,y1,x2,y2,ident,score,category=r[:7]
                rows.append([f,int(ident),float(x1),float(y1),float(x2-x1),float(y2-y1),float(score),int(category)])
        arr=np.asarray(rows,dtype=float).reshape(-1,8)
        with (out/f'{key}_tracks.csv').open('w',newline='') as handle:
            w=csv.writer(handle); w.writerow(['frame','id','left','top','width','height','score','coco_class']); w.writerows(rows)
        if key=='original':
            old=np.loadtxt(files['original_ocsort'],delimiter=',',skiprows=1,ndmin=2)
            order=lambda x:x[np.lexsort((x[:,1],x[:,0]))]
            assert old.shape==arr.shape and np.allclose(order(old),order(arr),atol=1e-4), 'Baseline mismatch'
        per={}
        for threshold in (.3,.5,.7):
            ids=np.zeros(len(gt),dtype=int); high=np.zeros(len(gt),dtype=bool)
            for f,ix in indices.items():
                t=arr[arr[:,0]==f]
                for i,j in assign(xyxy(gt[ix,2:6]),xyxy(t[:,2:6]),threshold).items(): ids[ix[i]]=int(t[j,1])
                hd=inputs[key][f][inputs[key][f][:,4]>=.25]
                for i in assign(xyxy(gt[ix,2:6]),hd[:,:4],threshold): high[ix[i]]=True
            per[str(threshold)]=metrics(gt,ids,high)
            if threshold==.5:
                all_ids[key]=ids
                for name,cohort in cohorts.items(): event_rows[name]+=score_cohort(gt,ids,cohort,key)
                selected+=score_cohort(gt,ids,cases,key)
        run={'config':key,'label':label,'metrics':per,'cohorts':{}}
        for name in cohorts:
            run['cohorts'][name]=dict(Counter(r['status'] for r in event_rows[name] if r['config']==key))
        runs.append(run)
        print(key,json.dumps({k:v for k,v in per['0.5'].items() if k!='identity_mixing_details'}),flush=True)
    for name,ev in event_rows.items(): save_csv(out/f'{name}_outcomes.csv',ev)
    save_csv(out/'selected_case_outcomes.csv',selected)
    save_csv(out/'matched_gt_ids.csv',[{'frame':int(g[0]),'gt_id':int(g[1]),**{k:int(v[i]) for k,v in all_ids.items()}} for i,g in enumerate(gt)])
    metrics_rows=[{'config':r['config'],'label':r['label'],**{k:v for k,v in r['metrics']['0.5'].items() if k!='identity_mixing_details'},
                  'fixed26_retained':r['cohorts']['fixed_detector_events'].get('retained_clean',0),
                  'baseline55_rescued':r['cohorts']['fixed_baseline_failure_events'].get('retained_clean',0)} for r in runs]
    save_csv(out/'metrics.csv',metrics_rows)
    for k,v in files.items(): assert sha(v)==protocol['inputs_sha256'][k]
    result={'protocol':protocol,'baseline_replay_verified':True,'intervention_counts':stats,'runs':runs,
            'fixed_cohort_sizes':{k:len(v) for k,v in cohorts.items()},'selected_cases':selected}
    (out/'summary.json').write_text(json.dumps(result,indent=2),encoding='utf-8')


if __name__=='__main__': main()
