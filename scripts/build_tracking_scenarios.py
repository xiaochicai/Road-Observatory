"""Build fixed cached-detection scenarios; never invoke a detector.

Natural cases are views of the immutable 600-frame cache. Synthetic interventions
retain full frame numbering and warm-up, and use GT solely to target corruption.
"""
import argparse
import csv
import hashlib
import json
from pathlib import Path
import shutil
import numpy as np
from analyze_failures import assign, ious, xyxy, save_csv


def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()


def modify_frame(boxes, target, mode, level, noise=(0.,0.)):
    x=boxes.copy()
    selected=np.flatnonzero(ious([target],boxes[:,:4])[0]>=.3)
    if mode=='dropout':
        x=np.delete(x,selected,axis=0)
    elif mode=='confidence':
        x[selected,4]=np.minimum(x[selected,4],level)
        assert np.array_equal(x[:,:4],boxes[:,:4]) and np.array_equal(x[:,5],boxes[:,5])
    elif mode=='jitter':
        w,h=target[2:]-target[:2]
        offset=np.array([noise[0]*level*w,noise[1]*level*h]*2)
        x[selected,:4]+=offset
        assert np.allclose(x[:,2:4]-x[:,:2],boxes[:,2:4]-boxes[:,:2],atol=1e-4)
        assert np.array_equal(x[:,4:],boxes[:,4:])
    else: raise ValueError(mode)
    return x,selected


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--project-root',type=Path,default=Path(__file__).resolve().parents[1])
    p.add_argument('--data-root',type=Path,default=Path('D:/BU/601/Datasets'))
    p.add_argument('--out',type=Path)
    a=p.parse_args(); root=a.project_root; out=a.out or root/'results/tracking_scenarios'
    out.mkdir(parents=True,exist_ok=True)
    source=root/'results/demo/detections.npz'; original_hash=sha(source)
    cache=np.load(source); base={f:cache[f'frame_{f}'] for f in range(1,601)}
    gtpath=a.data_root/'UAV-benchmark-MOTD_v1.0/GT/M1306_gt.txt'
    gt=np.loadtxt(gtpath,delimiter=',',ndmin=2)
    gt=gt[(gt[:,0]>=1)&(gt[:,0]<=600)&(gt[:,6]==1)]
    gt=gt[np.lexsort((gt[:,1],gt[:,0]))]
    with (root/'results/failure_analysis/frame_evidence.csv').open(encoding='utf-8-sig') as f:
        evidence={(int(r['frame']),int(r['gt_id'])):r for r in csv.DictReader(f)}
    # Choose an isolated, continuously detected and correctly baseline-tracked target.
    # Selection is based on source data only, before any new tracker is evaluated.
    candidates=[]
    for g in np.unique(gt[:,1]).astype(int):
        run=[]; runs=[]
        for row in gt[gt[:,1]==g]:
            f=int(row[0]); e=evidence[f,g]
            others=gt[(gt[:,0]==f)&(gt[:,1]!=g)]
            bb=xyxy([row[2:6]])[0]
            competition=float(ious([bb],xyxy(others[:,2:6])).max()) if len(others) else 0
            eligible=(int(e['high_detection'])==1 and int(e['occlusion_code'])==1 and int(e['ocsort_id'])>0 and competition<.1)
            if eligible:
                identity=int(e['ocsort_id'])
                if run and (f!=run[-1][0]+1 or identity!=run[-1][1]): runs.append(run); run=[]
                run.append((f,identity))
            elif run: runs.append(run); run=[]
        if run: runs.append(run)
        for run in runs:
            if len(run)>=90: candidates.append((len(run),int(g),run[0][0],run[-1][0]))
    if not candidates: raise ValueError('No qualifying >=90-frame clean anchor; revise protocol before construction')
    length,g,start,end=max(candidates,key=lambda x:(x[0],-x[1]))
    center=(start+end)//2; intervention_start=center-29; intervention_end=center+30
    assert start<=intervention_start-3 and end>=intervention_end+3
    motion=gt[(gt[:,1]==g)&(gt[:,0]>=intervention_start)&(gt[:,0]<=intervention_end)]
    centers=motion[:,2:4]+motion[:,4:6]/2
    shutil.copyfile(source,out/'baseline_detections.npz')
    manifest={'sequence':'M1306','frames':600,'source_sha256':original_hash,'gt_sha256':sha(gtpath),
              'cache_columns':['x1','y1','x2','y2','score','coco_class'],
              'replay_rule':'Replay frames 1..600 unchanged except documented interventions. Do not reset tracker at evaluation-window start. Never concatenate unrelated crops or renumber frames.',
              'anchor_selection':'Longest >=90-frame run of continuous GT, no-occlusion tag, original high-score detection, same baseline OC-SORT ID, max GT-other-GT IoU<0.1; source-selected, not outcome-selected.',
              'anchor':{'gt_id':g,'stable_start':start,'stable_end':end,'stable_frames':length,'edit_start':intervention_start,'edit_end':intervention_end,
                        'center_displacement_px':(centers[-1]-centers[0]).tolist()},
              'synthetic_rule':'GT targets all source detections with IoU>=0.3 to target. No GT-ID supplied to tracker. Removing candidates is an observation-gap stress test, not verified natural occlusion; weak overlapping candidates may remain below the gate.',
              'jitter_rule':'Shared frame-indexed uniform(-1,1) center offsets times target width/height and level, RNG seed601. Preserve sizes/scores/classes; no clipping or NMS.',
              'appearance_rule':'RGB/ReID trackers additionally need original frame paths or separately cached embeddings. Box/score caches alone do not contain appearance.',
              'scenarios':[]}
    natural=[('N1_long_weak_observation',4,32,114,'长时弱观测／树冠案例'),
             ('N2_short_association',32,331,333,'短时失配／框与关联竞争'),
             ('N3_low_score',53,140,184,'低置信度观测案例'),
             ('N4_ambiguous_overlap',61,102,133,'邻近车辆／重叠框歧义'),
             ('N5_annotation_gap',50,155,211,'标注缺口反例，单独报告')]
    for name,ident,before,after,label in natural:
        manifest['scenarios'].append({'name':name,'type':'natural_diagnostic','label':label,'cache':'baseline_detections.npz',
                                      'gt_id':ident,'edit_start':None,'edit_end':None,'before':before,'after':after,
                                      'evaluate_start':max(1,before-3),'evaluate_end':min(600,after+5),
                                      'natural_occlusion_recovery_eligible':False,
                                      'note':'Existing illustrative case, not a random sample or confirmed recovery-rate denominator.'})
    manifest['scenarios'].append({'name':'S0_clean_control','type':'synthetic_control','label':'干预前同一目标对照','cache':'baseline_detections.npz',
                                  'gt_id':g,'edit_start':None,'edit_end':None,'before':intervention_start-1,'after':intervention_end+1,
                                  'evaluate_start':intervention_start-3,'evaluate_end':intervention_end+3})
    noise=np.random.default_rng(601).uniform(-1,1,(601,2)); edits=[]
    specs=[(f'S_drop_{d:02d}','dropout',d) for d in (5,15,30,60)]+[
           ('S_conf_024','confidence',.24),('S_conf_014','confidence',.14),
           ('S_jitter_05','jitter',.05),('S_jitter_10','jitter',.10)]
    for name,mode,level in specs:
        lo=intervention_start; hi=lo+int(level)-1 if mode=='dropout' else intervention_end
        changed={}; edited_count=0
        for f in range(1,601):
            original=base[f]
            if lo<=f<=hi:
                target=xyxy(gt[(gt[:,0]==f)&(gt[:,1]==g),2:6])[0]
                x,selected=modify_frame(original,target,mode,level,noise[f]); edited_count+=len(selected)
                assert len(selected)>0
                for j in selected: edits.append({'scenario':name,'frame':f,'detection_index':int(j),'original_score':float(original[j,4])})
                if mode=='dropout': assert not np.any(ious([target],x[:,:4])>=.3)
            else:
                x=original.copy(); assert np.array_equal(x,original)
            changed[f'frame_{f}']=x
        path=out/f'{name}.npz'; np.savez_compressed(path,**changed)
        manifest['scenarios'].append({'name':name,'type':'synthetic_stress','label':f'{mode}={level}',
                                      'cache':path.name,'cache_sha256':sha(path),'gt_id':g,'edit_start':lo,'edit_end':hi,
                                      'before':lo-1,'after':hi+1,'evaluate_start':lo-3,'evaluate_end':hi+3,
                                      'mode':mode,'level':level,'edited_detection_slots':edited_count})
    assert sha(source)==original_hash
    (out/'manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
    common=['name','type','label','cache','gt_id','edit_start','edit_end','before','after','evaluate_start','evaluate_end']
    save_csv(out/'scenarios.csv',[{k:s.get(k,'') for k in common} for s in manifest['scenarios']])
    save_csv(out/'edited_detection_slots.csv',edits)
    print(json.dumps({'anchor':manifest['anchor'],'scenarios':len(manifest['scenarios']),'detector_inference':False},indent=2))


if __name__=='__main__': main()
