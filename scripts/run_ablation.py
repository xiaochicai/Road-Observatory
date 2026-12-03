"""Controlled 2 x 3 OC-SORT ablation on the immutable demo detection cache.

Diagnostic evaluation only, not an official UAVDT benchmark implementation.
"""
import argparse
import csv
import hashlib
import json
import time
from collections import Counter, defaultdict
from pathlib import Path
from types import SimpleNamespace

import numpy as np
from PIL import Image
from analyze_failures import assign, xyxy, save_csv


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def runs_for(gt, ids, identity):
    indices = np.flatnonzero(gt[:, 1] == identity)
    runs = []
    for i in indices:
        if not ids[i]:
            continue
        f, ident = int(gt[i, 0]), int(ids[i])
        if runs and f == runs[-1]['end'] + 1 and ident == runs[-1]['id']:
            runs[-1]['end'] = f
            runs[-1]['length'] += 1
        else:
            runs.append({'start': f, 'end': f, 'id': ident, 'length': 1})
    return runs


def metrics(gt, ids, high_match):
    breaks = stable = gaps = retained_gaps = 0
    for identity in np.unique(gt[:, 1]):
        blocks = runs_for(gt, ids, identity)
        gtframes = set(gt[gt[:, 1] == identity, 0].astype(int))
        for a, b in zip(blocks, blocks[1:]):
            if any(f not in gtframes for f in range(a['end']+1, b['start'])):
                continue
            change = a['id'] != b['id']
            breaks += int(change)
            stable += int(change and min(a['length'], b['length']) >= 3)
            if b['start'] > a['end'] + 1:
                gaps += 1
                retained_gaps += int(not change)
    # Identity mixing diagnostic: one predicted ID has >=3 GT matches to each of >=2 GT IDs.
    pairs = Counter((int(p), int(g)) for p,g in zip(ids,gt[:,1]) if p)
    owners = defaultdict(list)
    for (p,g), c in pairs.items():
        if c >= 3:
            owners[p].append(g)
    mixed = {p:g for p,g in owners.items() if len(g) >= 2}
    cross_gt = sum(ids[i] in mixed for i in range(len(ids)) if ids[i])
    # Fixed denominator of adjacent GT frame links. Failure includes absent output at either end.
    lookup = {(int(r[0]),int(r[1])):int(p) for r,p in zip(gt,ids)}
    link_n = link_fail = 0
    for (f,g), p in lookup.items():
        if (f+1,g) in lookup:
            q=lookup[f+1,g]
            link_n += 1
            link_fail += int(not p or not q or p != q)
    matched = int(np.count_nonzero(ids))
    missing_high = int(np.count_nonzero((ids == 0) & high_match))
    return {'matched_gt_boxes':matched,'coverage':matched/len(gt), 'unmatched_gt_boxes':len(gt)-matched,
            'unmatched_with_high_detection':missing_high,
            'id_changes_all_runs':breaks,'stable_id_changes':stable,
            'bounded_output_gaps':gaps, 'same_id_bounded_gaps':retained_gaps,
            'mixed_predicted_ids':len(mixed), 'gt_frames_on_mixed_ids':int(cross_gt),
            'adjacent_gt_links':link_n, 'failed_adjacent_links':link_fail,
            'identity_mixing_details':mixed}


def stable_window(lookup, gt_id, frames):
    vals=[lookup.get((f,gt_id),0) for f in frames]
    return vals[0] if vals and vals[0] and len(set(vals)) == 1 else 0


def score_cohort(gt, ids, cohort, name):
    lookup={(int(r[0]),int(r[1])):int(p) for r,p in zip(gt,ids)}
    result=[]
    for e in cohort:
        g,a,b=e['gt_id'],e['before'],e['after']
        pre=stable_window(lookup,g,range(a-2,a+1))
        post=stable_window(lookup,g,range(b,b+3))
        other_hits=sum(int(r[1]) != g and a-2 <= int(r[0]) <= b+2 and int(p)==pre
                       for r,p in zip(gt,ids)) if pre else 0
        status=('pre_unstable_or_missing' if not pre else 'post_unstable_or_missing' if not post else
                'changed_id' if pre != post else 'retained_but_mixed' if other_hits >= 3 else 'retained_clean')
        result.append(dict(config=name,**e,pre_id=pre,post_id=post,other_gt_matches=other_hits,status=status))
    return result


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--project-root',type=Path,default=Path(__file__).resolve().parents[1])
    p.add_argument('--data-root',type=Path,default=Path('D:/BU/601/Datasets'))
    p.add_argument('--out',type=Path)
    args=p.parse_args()
    root=args.project_root
    out=args.out or root/'results/ablation'
    out.mkdir(parents=True,exist_ok=True)
    demo=root/'results/demo'
    old=json.loads((demo/'summary.json').read_text())
    seq,n=old['sequence'],old['frames']
    if (seq,n) != ('M1306',600):
        raise ValueError('This experiment and case audit are scoped to M1306 frames 1–600.')
    gtpath=args.data_root/'UAV-benchmark-MOTD_v1.0/GT'/f'{seq}_gt.txt'
    gt=np.loadtxt(gtpath,delimiter=',',ndmin=2)
    gt=gt[(gt[:,0]>=1)&(gt[:,0]<=n)&(gt[:,6]==1)]
    gt=gt[np.lexsort((gt[:,1],gt[:,0]))]
    assert len(set(map(tuple,gt[:,:2]))) == len(gt)
    cachepath=demo/'detections.npz'
    cache=np.load(cachepath)
    dets={f:cache[f'frame_{f}'] for f in range(1,n+1)}
    shape=Image.open(args.data_root/'UAV-benchmark-M'/seq/'img000001.jpg').size[::-1]
    import ultralytics
    from ultralytics.engine.results import Boxes
    from ultralytics.trackers.oc_sort import OCSORT
    from ultralytics.utils import YAML
    cfgroot=Path(ultralytics.__file__).parent/'cfg/trackers'
    base=YAML.load(str(cfgroot/'ocsort.yaml'))
    assert base['track_buffer']==30 and not base['use_byte'], 'Original baseline config changed'
    frozen={k:v for k,v in base.items() if k not in ('use_byte','track_buffer')}
    grid=[(False,30),(True,30),(False,60),(True,60),(False,90),(True,90)]
    protocol={'sequence':seq,'frames':n,'gt_boxes':len(gt),'gt_ids':len(np.unique(gt[:,1])),
              'factors':{'use_byte':[False,True],'track_buffer':[30,60,90]},
              'fixed_parameters':frozen,'thresholds':[0.3,0.5,0.7], 'primary_iou':0.5,
              'stable_segment_min_frames':3,
              'detector_cohort':'Continuous valid GT; >=3 consecutive frames without high (>=0.25) matched detection, flanked immediately by >=3 high-matched frames each side. Built before tracker runs; same cohort for all configs.',
              'baseline_failure_cohort':'Original OC-SORT stable ID changes, continuous GT, pre/post 3-frame anchor windows; retrospective failure rescue, not overall recovery rate.',
              'primary_readout':['unmatched_gt_boxes','stable_id_changes','failed_adjacent_links'],
              'guardrail':'mixed_predicted_ids: same predicted ID matched to >=2 GT IDs with >=3 frames per GT. Diagnostic, not confirmed wrong merges.',
              'causal_scope':'Controlled software intervention on this fixed training clip; not evidence of held-out generalization.',
              'input_sha256':{'detections':digest(cachepath),'gt':digest(gtpath),
                              'original_ocsort_tracks':digest(demo/'ocsort_tracks.csv'),
                              'baseline_failure_events':digest(root/'results/failure_analysis/stable_id_changes.csv')},
              'ultralytics':ultralytics.__version__,
              'implementation_sha256':{f:digest(Path(ultralytics.__file__).parent/'trackers'/f) for f in ('oc_sort.py','byte_tracker.py')}}
    (out/'protocol.json').write_text(json.dumps(protocol,indent=2),encoding='utf-8')
    # Freeze observation-defined events before running any intervention.
    high_match=np.zeros(len(gt),dtype=bool)
    frame_indices={f:np.flatnonzero(gt[:,0]==f) for f in range(1,n+1)}
    for f,ix in frame_indices.items():
        high=dets[f][dets[f][:,4]>=.25]
        matched=assign(xyxy(gt[ix,2:6]),high[:,:4],.5)
        for i in matched:
            high_match[ix[i]]=True
    obs={(int(r[0]),int(r[1])):bool(v) for r,v in zip(gt,high_match)}
    cohort=[]
    for g in np.unique(gt[:,1]).astype(int):
        fs=sorted(int(r[0]) for r in gt if int(r[1])==g)
        blocks=[]
        for f in fs:
            if not obs[f,g]:
                if blocks and f==blocks[-1][-1]+1: blocks[-1].append(f)
                else: blocks.append([f])
        for block in blocks:
            a,b=block[0]-1,block[-1]+1
            if len(block)>=3 and all(obs.get((f,g),False) for f in list(range(a-2,a+1))+list(range(b,b+3))):
                cohort.append({'event':len(cohort)+1,'gt_id':int(g),'before':a,'after':b,'gap_frames':len(block)})
    save_csv(out/'fixed_detector_events.csv',cohort)
    baseline_events=[]
    with (root/'results/failure_analysis/stable_id_changes.csv').open(encoding='utf-8-sig') as handle:
        for row in csv.DictReader(handle):
            if row['tracker']=='ocsort' and row['diagnostic_category']!='gt_gap_unverified':
                baseline_events.append({'event':len(baseline_events)+1,**{k:int(row[k]) for k in ('gt_id','before','after','gap_frames')}})
    save_csv(out/'fixed_baseline_failure_events.csv',baseline_events)

    results,cohort_scores,baseline_scores,track_arrays,matched_arrays=[],[],[],{},{}
    for use_byte,buffer in grid:
        name=f'oc_byte{int(use_byte)}_buf{buffer}'
        cfg=dict(base,use_byte=use_byte,track_buffer=buffer)
        assert {k:v for k,v in cfg.items() if k not in ('use_byte','track_buffer')}==frozen
        tracker=OCSORT(SimpleNamespace(**cfg))
        rows=[]
        start=time.perf_counter()
        for f in range(1,n+1):
            pred=tracker.update(Boxes(dets[f],shape))
            for r in pred:
                x1,y1,x2,y2,ident,score,cls=r[:7]
                rows.append([f,int(ident),float(x1),float(y1),float(x2-x1),float(y2-y1),float(score),int(cls)])
        arr=np.asarray(rows,dtype=float).reshape(-1,8)
        assert len(set(map(tuple,arr[:,:2])))==len(arr)
        track_arrays[name]=arr
        with (out/f'{name}_tracks.csv').open('w',newline='') as handle:
            w=csv.writer(handle); w.writerow(['frame','id','left','top','width','height','score','coco_class']); w.writerows(rows)
        baseline_equal=None
        if not use_byte and buffer==30:
            original=np.loadtxt(demo/'ocsort_tracks.csv',delimiter=',',skiprows=1,ndmin=2)
            order=lambda x:x[np.lexsort((x[:,1],x[:,0]))]
            baseline_equal=original.shape==arr.shape and np.allclose(order(original),order(arr),atol=1e-4)
            if not baseline_equal: raise RuntimeError('Baseline replay differs from original')
        per_threshold={}
        for threshold in (.3,.5,.7):
            ids=np.zeros(len(gt),dtype=int)
            for f,ix in frame_indices.items():
                t=arr[arr[:,0]==f]
                pairs=assign(xyxy(gt[ix,2:6]),xyxy(t[:,2:6]),threshold)
                for i,j in pairs.items(): ids[ix[i]]=int(t[j,1])
            per_threshold[str(threshold)]=metrics(gt,ids,high_match)
            if threshold==.5:
                matched_arrays[name]=ids
                cohort_scores+=score_cohort(gt,ids,cohort,name)
                baseline_scores+=score_cohort(gt,ids,baseline_events,name)
        results.append({'config':name,'use_byte':use_byte,'track_buffer':buffer,'tracking_and_evaluation_seconds':time.perf_counter()-start,
                        'baseline_matches_original':baseline_equal,'metrics':per_threshold})
        print(name,json.dumps({k:v for k,v in per_threshold['0.5'].items() if k!='identity_mixing_details'}),flush=True)
    assert digest(cachepath)==protocol['input_sha256']['detections'] and digest(gtpath)==protocol['input_sha256']['gt']
    assert digest(demo/'ocsort_tracks.csv')==protocol['input_sha256']['original_ocsort_tracks']
    assert digest(root/'results/failure_analysis/stable_id_changes.csv')==protocol['input_sha256']['baseline_failure_events']
    for r in results:
        name=r['config']
        r['fixed_detector_events']=dict(Counter(e['status'] for e in cohort_scores if e['config']==name))
        r['baseline_failure_rescue']=dict(Counter(e['status'] for e in baseline_scores if e['config']==name))
    save_csv(out/'fixed_detector_event_outcomes.csv',cohort_scores)
    save_csv(out/'baseline_failure_rescue.csv',baseline_scores)
    save_csv(out/'metrics.csv',[{'config':r['config'],'use_byte':r['use_byte'],'buffer':r['track_buffer'],
        **{k:v for k,v in r['metrics']['0.5'].items() if k!='identity_mixing_details'},
        'fixed_event_retained_clean':r['fixed_detector_events'].get('retained_clean',0),
        'baseline_failures_rescued':r['baseline_failure_rescue'].get('retained_clean',0)} for r in results])
    save_csv(out/'matched_gt_ids.csv',[{'frame':int(g[0]),'gt_id':int(g[1]),**{name:int(ids[i]) for name,ids in matched_arrays.items()}} for i,g in enumerate(gt)])
    effects=[]
    byconfig={(r['use_byte'],r['track_buffer']):r for r in results}
    for a,b,label in [(byconfig[False,k],byconfig[True,k],f'byte_on_at_buffer{k}') for k in (30,60,90)]+[(byconfig[u,30],byconfig[u,k],f'buffer30_to_{k}_byte{int(u)}') for u in (False,True) for k in (60,90)]:
        effects.append({'contrast':label,'control':a['config'],'treatment':b['config'],
                        **{key:b['metrics']['0.5'][key]-a['metrics']['0.5'][key] for key in ('unmatched_gt_boxes','stable_id_changes','id_changes_all_runs','failed_adjacent_links','mixed_predicted_ids')},
                        'delta_coverage_pp':100*(b['metrics']['0.5']['coverage']-a['metrics']['0.5']['coverage'])})
    save_csv(out/'controlled_effects.csv',effects)
    output={'protocol':protocol,'fixed_detector_event_count':len(cohort),'baseline_failure_event_count':len(baseline_events),'runs':results,'contrasts':effects}
    (out/'summary.json').write_text(json.dumps(output,indent=2),encoding='utf-8')
    print('Frozen detector events:',len(cohort),'Baseline failure events:',len(baseline_events))
    from audit_ablation import main as audit_main
    from make_ablation_report import main as report_main
    audit_main()
    report_main()


if __name__=='__main__':
    main()
