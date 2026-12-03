"""Audit the preselected GT4 failure; record actual association costs and lifecycle."""
import argparse
import json
from pathlib import Path
from types import SimpleNamespace
import numpy as np
from PIL import Image
from analyze_failures import ious, xyxy


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--project-root',type=Path,default=Path(__file__).resolve().parents[1])
    p.add_argument('--data-root',type=Path,default=Path('D:/BU/601/Datasets'))
    p.add_argument('--out',type=Path)
    a=p.parse_args(); out=a.out or a.project_root/'results/ablation'
    import ultralytics
    from ultralytics.engine.results import Boxes
    from ultralytics.trackers.oc_sort import OCSORT
    from ultralytics.utils import YAML
    base=YAML.load(str(Path(ultralytics.__file__).parent/'cfg/trackers/ocsort.yaml'))
    cache=np.load(a.project_root/'results/demo/detections.npz')
    gt=np.loadtxt(a.data_root/'UAV-benchmark-MOTD_v1.0/GT/M1306_gt.txt',delimiter=',',ndmin=2)
    shape=Image.open(a.data_root/'UAV-benchmark-M/M1306/img000001.jpg').size[::-1]
    audit=[]
    class InspectOC(OCSORT):
        def get_dists(self, tracks, detections):
            self.phase='motion_association'
            return super().get_dists(tracks,detections)

        def _ocr_associate(self, tracks, dets, activated, refind):
            self.phase='last_observation_recovery'
            return super()._ocr_associate(tracks,dets,activated,refind)

        def _fuse_appearance(self,dists,tracks,detections,iou_dists=None):
            g=gt[(gt[:,0]==self.frame_id)&(gt[:,1]==4)&(gt[:,6]==1)]
            if 90<=self.frame_id<=114 and len(g):
                target=xyxy(g[:,2:6])
                for i,t in enumerate(tracks):
                    if t.track_id != 11: continue
                    for j,d in enumerate(detections):
                        overlap=float(ious(target,[d.xyxy])[0,0])
                        if overlap>=.5:
                            calls.append({'frame':self.frame_id,'stage':self.phase,'old_id':11,'detection_index':int(d.idx),
                                          'detection_score':float(d.score),'det_gt_iou':overlap,
                                          'association_cost':float(dists[i,j]),'threshold':float(self.args.match_thresh),
                                          'within_threshold':bool(dists[i,j]<=self.args.match_thresh),
                                          'old_predicted_box':t.xyxy.tolist(),'target_gt_box':target[0].tolist()})
            return dists
    for u,b in [(False,30),(True,30),(False,60),(True,60),(False,90),(True,90)]:
        calls=[]; states=[]
        tr=InspectOC(SimpleNamespace(**dict(base,use_byte=u,track_buffer=b)))
        for f in range(1,115):
            tr.update(Boxes(cache[f'frame_{f}'],shape))
            if f in (31,32,63,90,100,114):
                found=[(label,t) for label,pool in [('active',tr.tracked_stracks),('lost',tr.lost_stracks),('removed',tr.removed_stracks)] for t in pool if t.track_id==11]
                states.append({'frame':f,'old_id':11,'state':found[-1][0] if found else 'absent',
                               'last_observed':int(found[-1][1].end_frame) if found else None})
        audit.append({'config':f'oc_byte{int(u)}_buf{b}','states':states,'cost_checks':calls})
    (out/'gt4_association_audit.json').write_text(json.dumps(audit,indent=2),encoding='utf-8')
    for r in audit:
        print(r['config'],r['states'][-1], 'candidate_checks',len(r['cost_checks']),
              'passes',sum(c['within_threshold'] for c in r['cost_checks']))


if __name__=='__main__': main()
