"""Diagnostic analysis of cached M1306 demo. Not an official MOT evaluator.

Run with the project's Python. No detector inference or parameter tuning.
"""
import argparse
import base64
import csv
import gzip
import html
import json
from collections import Counter, defaultdict
from pathlib import Path
from types import SimpleNamespace

import numpy as np
from scipy.optimize import linear_sum_assignment
from PIL import Image, ImageDraw, ImageFont


def xyxy(a):
    b = np.asarray(a, dtype=float).reshape(-1, 4).copy()
    b[:, 2:] += b[:, :2]
    return b


def ious(a, b):
    a, b = np.asarray(a).reshape(-1, 4), np.asarray(b).reshape(-1, 4)
    inter = np.maximum(0, np.minimum(a[:, None, 2:], b[None, :, 2:]) -
                       np.maximum(a[:, None, :2], b[None, :, :2])).prod(2)
    area_a = (a[:, 2:] - a[:, :2]).prod(1)
    area_b = (b[:, 2:] - b[:, :2]).prod(1)
    return inter / np.maximum(area_a[:, None] + area_b[None, :] - inter, 1e-9)


def assign(a, b, threshold):
    sim = ious(a, b)
    if not sim.size:
        return {}
    # Maximize valid cardinality first, then total IoU. No temporal continuity bias.
    cost = np.where(sim >= threshold, -1000 - sim, 0)
    r, c = linear_sum_assignment(cost)
    return {int(x): int(y) for x, y in zip(r, c) if sim[x, y] >= threshold}


def save_csv(path, rows):
    if not rows:
        path.write_text('', encoding='utf-8-sig')
        return
    with path.open('w', newline='', encoding='utf-8-sig') as f:
        w = csv.DictWriter(f, list(rows[0]))
        w.writeheader()
        w.writerows(rows)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--project-root', type=Path, default=Path(__file__).resolve().parents[1])
    p.add_argument('--data-root', type=Path, default=Path('D:/BU/601/Datasets'))
    p.add_argument('--out', type=Path)
    args = p.parse_args()
    root = args.project_root
    out = args.out or root / 'results/failure_analysis'
    out.mkdir(parents=True, exist_ok=True)
    demo = root / 'results/demo'
    summary = json.loads((demo / 'summary.json').read_text())
    n, seq = summary['frames'], summary['sequence']
    gtroot = args.data_root / 'UAV-benchmark-MOTD_v1.0/GT'
    gt = np.loadtxt(gtroot / f'{seq}_gt.txt', delimiter=',', ndmin=2)
    gt = gt[(gt[:, 0] >= 1) & (gt[:, 0] <= n) & (gt[:, 6] == 1)]
    assert len(set(map(tuple, gt[:, :2]))) == len(gt), 'Duplicate GT frame/ID'
    source_size = Image.open(args.data_root / 'UAV-benchmark-M' / seq / 'img000001.jpg').size
    whole = np.loadtxt(gtroot / f'{seq}_gt_whole.txt', delimiter=',', ndmin=2)
    occ = {(int(r[0]), int(r[1])): int(r[7]) for r in whole}
    cache = np.load(demo / 'detections.npz')
    dets = {f: cache[f'frame_{f}'] for f in range(1, n + 1)}
    tracks = {}
    for name in ('bytetrack', 'ocsort'):
        arr = np.loadtxt(demo / f'{name}_tracks.csv', delimiter=',', skiprows=1, ndmin=2)
        tracks[name] = {f: arr[arr[:, 0] == f] for f in range(1, n + 1)}
        assert len(set(map(tuple, arr[:, :2]))) == len(arr), 'Duplicate frame/ID'

    # Replay identical detections to inspect actual lifecycle; verify against saved CSV.
    import ultralytics
    from ultralytics.engine.results import Boxes
    from ultralytics.trackers.byte_tracker import BYTETracker
    from ultralytics.trackers.oc_sort import OCSORT
    from ultralytics.utils import YAML
    configroot = Path(ultralytics.__file__).parent / 'cfg/trackers'
    state, configs, verified = {}, {}, {}
    for name, cls in [('bytetrack', BYTETracker), ('ocsort', OCSORT)]:
        cfg = YAML.load(str(configroot / f'{name}.yaml'))
        configs[name] = cfg
        tracker = cls(SimpleNamespace(**cfg))
        state[name] = {}
        exact = True
        for f in range(1, n + 1):
            pred = tracker.update(Boxes(dets[f], source_size[::-1]))
            expected = tracks[name][f]
            actual = np.asarray(pred).reshape(-1, 8)[:, :7].copy()
            if len(actual):
                actual[:, 2:4] -= actual[:, :2]
                actual = actual[np.argsort(actual[:, 4])]
            wanted = expected[np.argsort(expected[:, 1])][:, [2, 3, 4, 5, 1, 6, 7]]
            exact &= actual.shape == wanted.shape and np.allclose(actual, wanted, atol=1e-4)
            state[name][f] = {int(t.track_id): {'state': label, 'last_observed': int(t.end_frame)}
                for label, pool in [('active', tracker.tracked_stracks), ('lost', tracker.lost_stracks),
                                    ('removed', tracker.removed_stracks)] for t in pool}
        verified[name] = bool(exact)
        if not exact:
            raise RuntimeError(f'{name} replay differs from saved results; cannot attribute lifecycle')

    all_results, evidence_by_threshold = {}, {}
    for threshold in (0.3, 0.5, 0.7):
        rows, lookup = [], {}
        for f in range(1, n + 1):
            g = gt[gt[:, 0] == f]
            boxes = xyxy(g[:, 2:6])
            d = dets[f]
            da = assign(boxes, d[:, :4], threshold)
            high = d[d[:, 4] >= 0.25]
            ha = assign(boxes, high[:, :4], threshold)
            ta = {name: assign(boxes, xyxy(t[f][:, 2:6]), threshold) for name, t in tracks.items()}
            for i, r in enumerate(g):
                identity = int(r[1])
                row = {'frame': f, 'gt_id': identity, 'occlusion_code': occ.get((f, identity), -1),
                       'gt_width': r[4], 'gt_height': r[5],
                       'detection': int(i in da), 'high_detection': int(i in ha),
                       'detection_score': float(d[da[i], 4]) if i in da else 0.0}
                for name in tracks:
                    row[name + '_id'] = int(tracks[name][f][ta[name][i], 1]) if i in ta[name] else 0
                rows.append(row)
                lookup[f, identity] = row
        counts = {'gt_boxes': len(rows), 'gt_ids': len(set(gt[:, 1])),
                  'detection_recall': sum(r['detection'] for r in rows) / len(rows),
                  'high_detection_recall': sum(r['high_detection'] for r in rows) / len(rows)}
        events = []
        for name in tracks:
            matched = sum(r[name + '_id'] != 0 for r in rows)
            counts[name] = {'matched_gt_boxes': matched, 'coverage': matched / len(rows),
                           'unmatched_with_high_detection': sum(not r[name + '_id'] and r['high_detection'] for r in rows),
                           'unmatched_low_only': sum(not r[name + '_id'] and r['detection'] and not r['high_detection'] for r in rows),
                           'unmatched_no_detection': sum(not r[name + '_id'] and not r['detection'] for r in rows)}
            for identity in sorted(set(gt[:, 1].astype(int))):
                observed = [r for r in rows if r['gt_id'] == identity and r[name + '_id']]
                runs = []
                for r in observed:
                    if runs and r[name + '_id'] == runs[-1][-1][name + '_id'] and r['frame'] == runs[-1][-1]['frame'] + 1:
                        runs[-1].append(r)
                    else:
                        runs.append([r])
                # Adjacent matched runs; never jump across an intervening different ID.
                for a, b in zip(runs, runs[1:]):
                    if len(a) < 3 or len(b) < 3 or a[-1][name + '_id'] == b[0][name + '_id']:
                        continue
                    before, after = a[-1]['frame'], b[0]['frame']
                    old, new = a[-1][name + '_id'], b[0][name + '_id']
                    interval = [lookup.get((f, identity)) for f in range(before + 1, after)]
                    valid = [r for r in interval if r]
                    oldstate = state[name][after].get(old, {'state': 'absent', 'last_observed': None})
                    removed = oldstate['state'] == 'removed'
                    category = ('gt_gap_unverified' if len(valid) != len(interval) else
                                'expired_track' if removed else
                                'detection_gap' if valid and not any(r['detection'] for r in valid) else
                                'low_confidence_gap' if valid and not any(r['high_detection'] for r in valid) else
                                'association_or_localization')
                    events.append({'tracker': name, 'gt_id': int(identity), 'before': before, 'after': after,
                                   'gap_frames': after-before-1, 'old_id': old, 'new_id': new,
                                   'stable_before_frames': len(a), 'stable_after_frames': len(b),
                                   'gt_present_gap_frames': len(valid),
                                   'det_present_gap_frames': sum(r['detection'] for r in valid),
                                   'high_present_gap_frames': sum(r['high_detection'] for r in valid),
                                   'old_state_at_return': oldstate['state'],
                                   'old_last_observed': oldstate['last_observed'],
                                   'return_detection': b[0]['detection'],
                                   'return_high_detection': b[0]['high_detection'],
                                   'diagnostic_category': category})
            counts[name]['stable_id_changes'] = sum(e['tracker'] == name for e in events)
            counts[name]['event_categories'] = dict(Counter(e['diagnostic_category'] for e in events if e['tracker'] == name))
            assert matched + sum(counts[name][k] for k in ('unmatched_with_high_detection', 'unmatched_low_only', 'unmatched_no_detection')) == len(rows)
        all_results[str(threshold)] = counts
        evidence_by_threshold[threshold] = (rows, lookup, events)
    rows, lookup, events = evidence_by_threshold[0.5]
    save_csv(out / 'frame_evidence.csv', rows)
    save_csv(out / 'stable_id_changes.csv', events)

    # Complete inventory of annotation gaps bounded within these 600 frames.
    gaps = []
    for identity in sorted(set(gt[:, 1].astype(int))):
        fs = sorted(gt[gt[:, 1] == identity, 0].astype(int))
        for a, b in zip(fs, fs[1:]):
            if b > a + 1:
                gap = {'gt_id': int(identity), 'before': int(a), 'after': int(b), 'missing_frames': int(b-a-1)}
                for name in tracks:
                    gap[name + '_pre_id'] = lookup[a, identity][name + '_id']
                    gap[name + '_post_id'] = lookup[b, identity][name + '_id']
                gaps.append(gap)
    save_csv(out / 'annotation_gaps.csv', gaps)
    byocc = {}
    for code in (1, 2, 3, 4):
        group = [r for r in rows if r['occlusion_code'] == code]
        byocc[code] = {'gt_boxes': len(group), 'detection_recall': sum(r['detection'] for r in group)/max(1,len(group))}
    result = {'sequence': seq, 'frames': n, 'ultralytics': ultralytics.__version__, 'source_size': source_size,
              'replay_matches_saved_csv': verified,
              'threshold_sensitivity': all_results, 'occlusion_strata': byocc,
              'annotation_gaps': gaps, 'configs': configs,
              'limitations': ['Exploratory first 600 training frames, not held-out benchmark.',
                              'Independent per-frame one-to-one IoU matching; no official IDSW/IDF1/HOTA claim.',
                              'Unmatched predictions are not called false positives: ignore regions and unmatched GT need official preprocessing.',
                              'Diagnostic categories are evidence buckets, not causal proof. Stable ID change requires >=3 consecutive matched frames on both sides.',
                              'Missing GT is not proof of physical occlusion; no recovery rate claimed for unreviewed annotation gaps.']}
    (out / 'summary.json').write_text(json.dumps(result, indent=2), encoding='utf-8')
    with gzip.open(out / 'tracker_lifecycle.json.gz', 'wt', encoding='utf-8') as handle:
        json.dump(state, handle)

    # Choose representative evidence buckets deterministically, plus longest bounded GT gap.
    selected = []
    for name in tracks:
        for cat in ('association_or_localization', 'detection_gap', 'low_confidence_gap', 'expired_track'):
            candidates = [e for e in events if e['tracker'] == name and e['diagnostic_category'] == cat]
            if candidates:
                selected.append(max(candidates, key=lambda e: (min(e['stable_before_frames'], e['stable_after_frames']), -e['gap_frames'])))
    if gaps:
        g = max(gaps, key=lambda e: e['missing_frames'])
        selected.append(dict(g, tracker='annotation', old_id=0, new_id=0, gap_frames=g['missing_frames'], diagnostic_category='gt_gap_unverified'))
    font = ImageFont.truetype('C:/Windows/Fonts/arial.ttf', 17)
    cards = []
    for k, e in enumerate(selected, 1):
        identity, before, after = e['gt_id'], e['before'], e['after']
        frames = sorted(set([max(1,before-2), before, (before+after)//2, after, min(n,after+2)]))
        evidence_gt = gt[(gt[:,1] == identity) & (gt[:,0] >= before-2) & (gt[:,0] <= after+2)]
        bb = xyxy(evidence_gt[:,2:6])
        center = ((bb[:,:2].min(0) + bb[:,2:].max(0))/2)
        span = np.maximum(bb[:,2:].max(0)-bb[:,:2].min(0)+100, [220,160])
        original = Image.open(args.data_root / 'UAV-benchmark-M' / seq / f'img{before:06d}.jpg')
        w,h = original.size
        x0,y0 = np.maximum(0, center-span/2).astype(int)
        x1,y1 = np.minimum([w,h], center+span/2).astype(int)
        sheet = Image.new('RGB', (420*len(frames), 390), '#15202b')
        draw = ImageDraw.Draw(sheet)
        draw.text((12,8), f'Case {k}: GT {identity} | {e["tracker"]} | {e["diagnostic_category"]}', font=font, fill='white')
        draw.text((12,32), 'Green=GT   Yellow=detection+score   Cyan=ByteTrack   Magenta=OC-SORT', font=font, fill='white')
        for j,f in enumerate(frames):
            im = Image.open(args.data_root / 'UAV-benchmark-M' / seq / f'img{f:06d}.jpg').convert('RGB')
            d = ImageDraw.Draw(im)
            rr = gt[(gt[:,0] == f)&(gt[:,1] == identity)]
            target = xyxy(rr[:,2:6])
            for box in target:
                d.rectangle(tuple(box), outline='#00ff44', width=3)
            # Draw nearby candidates overlapping the common crop; keep labels readable.
            for box in dets[f]:
                if box[2] >= x0 and box[0] <= x1 and box[3] >= y0 and box[1] <= y1:
                    d.rectangle(tuple(box[:4]), outline='yellow', width=1)
                    d.text((box[0],box[1]-15), f'{box[4]:.2f}', fill='yellow', font=font, stroke_width=1, stroke_fill='black')
            for name,color,offset in [('bytetrack','cyan',0),('ocsort','#ff55ff',18)]:
                for r in tracks[name][f]:
                    box=xyxy([r[2:6]])[0]
                    if len(target) and ious(target,[box]).max() >= .1:
                        d.rectangle(tuple(box),outline=color,width=2)
                        d.text((box[0],box[3]+offset),f'{name[:2]} {int(r[1])}',font=font,fill=color,stroke_width=1,stroke_fill='black')
            crop=im.crop((x0,y0,x1,y1))
            scale=min(410/crop.width,260/crop.height)
            crop=crop.resize((int(crop.width*scale),int(crop.height*scale)),Image.Resampling.LANCZOS)
            sheet.paste(crop,(j*420+5,95))
            row=lookup.get((f,identity))
            caption=f'Frame {f} | GT '+('present' if row else 'ABSENT')
            draw.text((j*420+8,65),caption,font=font,fill='white')
            if row:
                draw.text((j*420+8,365),f'Det {row["detection_score"]:.2f} | BT {row["bytetrack_id"]} | OC {row["ocsort_id"]}',font=font,fill='white')
        path=out/f'case_{k:02d}.jpg'
        sheet.save(path, quality=92)
        cards.append((e,path))
    save_csv(out/'selected_cases.csv', [dict(case=i+1, **e) for i,(e,_) in enumerate(cards) if e['tracker'] != 'annotation'])
    def table(data):
        if not data: return '<p>None</p>'
        return '<table><tr>'+''.join(f'<th>{html.escape(str(k))}</th>' for k in data[0])+'</tr>'+''.join('<tr>'+''.join(f'<td>{html.escape(str(v))}</td>' for v in r.values())+'</tr>' for r in data)+'</table>'
    mainstats=all_results['0.5']
    metrics=[{'方法':name, 'GT覆盖率':f'{mainstats[name]["coverage"]:.1%}', '稳定ID变化事件':mainstats[name]['stable_id_changes'],
              '未匹配GT:无检测':mainstats[name]['unmatched_no_detection'], '未匹配GT:仅低分':mainstats[name]['unmatched_low_only'],
              '未匹配GT:有高分检测':mainstats[name]['unmatched_with_high_detection']} for name in tracks]
    body=f'''<!doctype html><html lang="zh"><meta charset="utf-8"><title>M1306 失败分析</title>
<style>body{{font:17px/1.65 'Microsoft YaHei',sans-serif;max-width:1300px;margin:40px auto;padding:0 24px;color:#173047;background:#f4f7fa}}h1,h2{{line-height:1.3}}section{{background:white;padding:24px;margin:22px 0;border-radius:12px}}table{{border-collapse:collapse;width:100%;font-size:14px}}td,th{{border:1px solid #cad5df;padding:9px;text-align:left}}img{{width:100%;height:auto}}code{{background:#eef2f5}}.note{{color:#53677a}}</style>
<h1>从“能运行”到“定位失败”</h1><p>{seq} · 前 {n} 帧 / 20 秒 · 固定 YOLO11s 检测 · ByteTrack 与 OC-SORT</p>
<section><h2>1. 评估定义</h2><p>使用 MOT GT 中 score=1 的车辆框。每帧独立一对一 Hungarian 匹配，IoU ≥ 0.5；优先最大化有效匹配数量，再最大化 IoU。检测阈值为原缓存的 0.1，高分检测定义为 ≥0.25。类别统一视作车辆。</p>
<p>稳定 ID 变化：同一 GT 相邻的两段连续匹配，前后各至少 3 帧，预测 ID 不同。中间可有未匹配帧，但不跳过其他已匹配 ID。这是诊断指标，不能称为官方 ID switches。</p>
<p>回放两种 tracker 与原 CSV 逐帧数值一致：{verified}。因此轨迹是否 lost/removed 可用回放状态核实。没有重新运行检测器或调参。</p></section>
<section><h2>2. 检测与追踪覆盖</h2><p>共 {mainstats['gt_boxes']} 个有效 GT 框，{mainstats['gt_ids']} 个 GT ID。检测覆盖率 {mainstats['detection_recall']:.1%}；高分检测覆盖率 {mainstats['high_detection_recall']:.1%}。</p>{table(metrics)}
<h3>按遮挡标签的检测覆盖率</h3>{table([{'遮挡': {1:'无',2:'重度',3:'中度',4:'轻度'}[code], 'GT框':v['gt_boxes'], '检测覆盖率':f'{v["detection_recall"]:.1%}'} for code,v in byocc.items()])}
<p class="note">分母是有效 GT 框数，不是车辆数。追踪输出经过滤波，覆盖率可能与检测覆盖率不同；低 IoU 可能是定位偏差，不能一概称为漏检。未匹配预测未作误检结论，未完成官方 ignore-region 处理。</p></section>
<section><h2>3. 如何判断原因</h2><p>无检测：该 GT 没有达到匹配门槛的缓存检测；仅低分：存在 ≥0.1 检测，但没有 ≥0.25 检测；有高分仍无轨迹：优先检查关联门槛、初始化和定位。轨迹过期只在回放状态显示 removed 时标记。几种因素可能共同作用，分类是诊断线索，不是因果证明。</p>
<p><b>已核实的案例：</b>GT 4 在树冠附近长时间缺少稳定观测，ByteTrack 原轨迹最后更新于帧31，OC-SORT 于帧32；帧114重新稳定匹配时，两条旧轨迹均已 removed，恢复为新ID。这支持“观测缺失 + 生命周期上限”这一解释，而不是单纯缺少外观特征。</p>
<p>GT 32 在帧330–333附近，两种方法均换ID，旧轨迹尚处于 lost；中间仍有检测，属于关联/定位候选问题。GT 61 的匹配在密集车辆区域不稳定，仅凭本图不足以确认纯粹的真实换车，需重点检查重叠框与低置信度观测。</p>
<p>GT 50 的标注从155跳到211，但两种方法在前后均对应ID 2；这直接说明“标注缺口”等同于“tracker失去观测”的假设不成立。</p>
<p>当前 OC-SORT 的 use_byte=False；ByteTrack 有低分第二轮关联。这是明确的配置差异。是否导致收益仍需后续受控开关实验。</p>
<pre>{html.escape(json.dumps({name:mainstats[name]['event_categories'] for name in tracks},indent=2))}</pre></section>
<section><h2>4. 代表性证据图</h2><p>按 tracker 和诊断类别，优先选前后稳定匹配段较长的案例；这是案例展示，不是随机样本，也不用于估计总体恢复率。GT 缺失期间不插值、不臆测车辆位置。</p>'''
    for i,(e,path) in enumerate(cards,1):
        body+=f'<h3>案例 {i} · GT {e["gt_id"]} · {e["tracker"]}</h3><p>{html.escape(json.dumps(e,ensure_ascii=False))}</p><img src="data:image/jpeg;base64,{base64.b64encode(path.read_bytes()).decode()}">'
    body+=f'''</section><section><h2>5. 标注缺口必须单独处理</h2>{table(gaps)}<p>这些是本 600 帧内前后均有 GT 的全部标注缺口。标注缺口不自动等于自然遮挡，前后单帧 ID 也不足以判定恢复。需要结合原图/视频人工确认。超出 600 帧的重现不在本次范围内。</p></section>
<section><h2>6. IoU 敏感性</h2>{table([{'IoU':t,'检测覆盖率':f'{v["detection_recall"]:.1%}',**{name+'覆盖率':f'{v[name]["coverage"]:.1%}' for name in tracks},**{name+'稳定ID变化':v[name]['stable_id_changes'] for name in tracks}} for t,v in all_results.items()])}<p>对门槛敏感的结果需要检查框定位，不能把所有差异归因于身份关联。</p></section>
<section><h2>7. 下一步实验</h2><p>优先固定检测，单独切换 OC-SORT use_byte；针对确认为 removed 的案例测试 buffer；针对高分检测存在且轨迹未过期的案例分析匹配门槛与运动预测，再引入外观或相机运动补偿。分别报告收益和错误合并风险。</p><p class="note">本报告是训练序列局部诊断，不是 held-out benchmark。不报告官方 IDF1、HOTA 或自然遮挡恢复率。配置与逐帧证据见同目录 CSV/JSON。</p></section></html>'''
    (out/'report.html').write_text(body,encoding='utf-8')
    print(json.dumps({'summary':mainstats,'cases':selected,'gaps':gaps},indent=2))


if __name__ == '__main__':
    main()
