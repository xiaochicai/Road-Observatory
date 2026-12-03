"""Generate standalone figures and Chinese report for the GT-assisted experiment."""
import argparse
import base64
import csv
import html
import json
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap
from matplotlib.patches import Patch
from analyze_failures import save_csv


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--project-root',type=Path,default=Path(__file__).resolve().parents[1])
    p.add_argument('--data-root',type=Path,default=Path('D:/BU/601/Datasets'))
    p.add_argument('--out',type=Path)
    a=p.parse_args(); out=a.out or a.project_root/'results/detection_oracle'
    s=json.loads((out/'summary.json').read_text()); runs=s['runs']; by={r['config']:r for r in runs}
    m=lambda key:by[key]['metrics']['0.5']
    retained=lambda key:by[key]['cohorts']['fixed_detector_events'].get('retained_clean',0)
    rescued=lambda key:by[key]['cohorts']['fixed_baseline_failure_events'].get('retained_clean',0)
    labels=['A 原始','B 修坐标','C 理想GT','B＋有效框提分','B＋补框','B 绑定≥0.5']
    colors=['#526d91','#008d83','#d18a27','#6c76b8','#62a291','#9da8b8']
    plt.rcParams.update({'font.family':'Microsoft YaHei','axes.unicode_minus':False,'font.size':11,
                         'axes.spines.top':False,'axes.spines.right':False,'figure.facecolor':'#f4f7fb',
                         'axes.labelcolor':'#19344c','text.color':'#19344c'})
    fig,axes=plt.subplots(2,2,figsize=(13,8))
    sets=[('GT框覆盖率（%）',[m(r['config'])['coverage']*100 for r in runs],'%'),
          ('稳定ID变化候选数',[m(r['config'])['stable_id_changes'] for r in runs],''),
          ('固定26个事件：保持原ID且窗口无混用',[retained(r['config']) for r in runs],''),
          ('跨车辆身份混用候选ID数',[m(r['config'])['mixed_predicted_ids'] for r in runs],'')]
    for ax,(title,vals,unit) in zip(axes.flat,sets):
        ax.bar(range(6),vals,color=colors,width=.65)
        for j,v in enumerate(vals): ax.text(j,v+max(vals)*.025,f'{v:.1f}' if unit else str(v),ha='center',fontsize=11)
        ax.set_title(title,loc='left',fontsize=12,pad=13); ax.set_xticks(range(6),labels,rotation=18,ha='right',fontsize=9)
        ax.set_ylim(0,max(vals)*1.2 if max(vals) else 1); ax.grid(axis='y',alpha=.15); ax.set_axisbelow(True)
    fig.suptitle('检测观测干预：定位、置信度与缺失观测的作用',x=.06,ha='left',fontsize=19)
    fig.text(.06,.915,'OC-SORT固定原配置；M1306前600帧；GT辅助诊断，非真实模型性能',fontsize=11,color='#526d80')
    fig.subplots_adjust(top=.84,bottom=.13,left=.07,right=.98,wspace=.25,hspace=.6)
    fig.savefig(out/'oracle_overview.png',dpi=160); plt.close(fig)
    with (out/'matched_gt_ids.csv').open(encoding='utf-8-sig') as f: rows=list(csv.DictReader(f))
    lookup={(int(r['frame']),int(r['gt_id'])):r for r in rows}
    cmap=ListedColormap(['#dce3ec','#008d83','#dc715a','#263e54','#e7bd55'])
    cases=[(4,1,160,30,32,'GT4：补充缺失观测保住身份；仅修坐标或提分仍未恢复'),
           (32,300,350,329,331,'GT32：修坐标＋提高有效框分数恢复原ID'),
           (53,120,200,138,140,'GT53：修坐标＋提高有效框分数恢复原ID')]
    mainkeys=['original','geometry','geometry_confidence','geometry_complete','ideal_gt']
    rowlabels=['A 原始','B 修坐标','B＋有效框提分','B＋补框','C 理想GT']
    fig,axes=plt.subplots(3,1,figsize=(13,8))
    for ax,(g,start,end,pa,pb,title) in zip(axes,cases):
        data=[]
        for key in mainkeys:
            anchor=[int(lookup.get((f,g),{}).get(key,0)) for f in range(pa,pb+1)]
            old=anchor[0] if anchor[0] and len(set(anchor))==1 else 0
            vals=[]
            for f in range(start,end+1):
                r=lookup.get((f,g)); ident=int(r[key]) if r else 0
                vals.append(3 if r is None else 0 if not ident else 4 if not old else 1 if ident==old else 2)
            data.append(vals)
        ax.imshow(data,cmap=cmap,vmin=0,vmax=4,interpolation='nearest',aspect='auto',extent=(start-.5,end+.5,4.5,-.5))
        ax.set_yticks(range(5),rowlabels); ax.set_xlabel('帧号'); ax.set_title(title,loc='left',fontsize=12,pad=9)
        for y in np.arange(.5,4.5,1): ax.axhline(y,color='white',lw=1.5)
    fig.suptitle('同一组案例：不同观测修复解决的问题并不相同',x=.15,ha='left',fontsize=18)
    fig.legend(handles=[Patch(color=cmap(i),label=t) for i,t in enumerate(['无匹配轨迹','与事件前原ID相同','匹配到其他ID','无有效GT','事件前无稳定ID，无法比较'])],loc='lower center',ncol=3,fontsize=10,frameon=False)
    fig.subplots_adjust(top=.89,bottom=.15,left=.15,right=.98,hspace=.7)
    fig.savefig(out/'oracle_case_timelines.png',dpi=160); plt.close(fig)

    mixed=[]
    for pid,ids in m('ideal_gt')['identity_mixing_details'].items():
        for g in ids:
            frames=[int(r['frame']) for r in rows if r['ideal_gt']==pid and int(r['gt_id'])==g]
            mixed.append({'predicted_id':int(pid),'gt_id':g,'first_frame':min(frames),'last_frame':max(frames),'matched_frames':len(frames)})
    save_csv(out/'ideal_identity_mixing_intervals.csv',mixed)
    head=['组别','覆盖率','未匹配GT框','输出空档','稳定ID变化候选','混用候选ID','固定26事件保ID','原55失败挽救']
    tab=[]
    for r in runs:
        k=r['config']; v=m(k)
        tab.append([r['label'],f'{v["coverage"]:.2%}',v['unmatched_gt_boxes'],v['bounded_output_gaps'],v['stable_id_changes'],v['mixed_predicted_ids'],retained(k),rescued(k)])
    mdtable='| '+' | '.join(head)+' |\n| '+' | '.join(['---']*len(head))+' |\n'+''.join('| '+' | '.join(map(str,r))+' |\n' for r in tab)
    text=f'''# 检测观测质量的GT辅助诊断实验

## 结论

在当前600帧训练片段中，观测输入质量是重要瓶颈；检测足够可靠时，原OC-SORT在连续GT区间的身份保持大幅改善。不能将问题单独归因于框坐标抖动，也不能据此声称“改好YOLO就解决全部追踪问题”。

## 设计：固定tracker，只改变输入

全部使用原OC-SORT配置（use_byte=False、buffer=30），不修改任何匹配、生命周期或运动参数。GT ID只用于干预构造和评价，从不进入tracker；输入只有xyxy、score、class六列。GT缺失期间不插值。

- A 原始检测：逐帧核对与原CSV一致。
- B 只修坐标：原检测与GT进行一对一IoU≥0.3绑定，只替换绑定检测的坐标；分数、类别、数量、顺序及未绑定检测完全保留，不补缺失、不重新NMS。用0.5绑定门槛另做敏感性检查。
- C 理想GT观测：仅输入有效MOT GT框，分数0.99，类别统一为车辆。它同时修复坐标、分数、缺失观测并移除多余框，是组合诊断参照，不是单变量补框实验，也不是可部署模型。
- 两个辅助对照从B出发：只将GT绑定的有效检测提高到0.99分，或只追加原来没有绑定检测的GT框（新增框0.99分），其余输入保留。

主绑定共{s['intervention_counts'][0]['original_bound_gt']:,}个GT框，另有{s['intervention_counts'][0]['original_unbound_gt']:,}个GT框没有达到0.3绑定门槛；其中{s['intervention_counts'][0]['bound_below_high_threshold']:,}个绑定检测低于原0.25高分门槛。“未绑定”不严格等于完全漏检，也可能是框偏差。

## 实验结果

{mdtable}
![输入干预汇总](oracle_overview.png)

### 坐标不稳定是因素之一，但不足以解释全部失败

只修坐标后，覆盖率增加{100*(m('geometry')['coverage']-m('original')['coverage']):.2f}个百分点，稳定ID变化候选从{m('original')['stable_id_changes']}降到{m('geometry')['stable_id_changes']}；原55个失败中挽救{rescued('geometry')}个。但输出空档从{m('original')['bounded_output_gaps']}变为{m('geometry')['bounded_output_gaps']}，混用候选从{m('original')['mixed_predicted_ids']}变为{m('geometry')['mixed_predicted_ids']}。因此不能仅凭较少ID变化断言全面改善。输出空档统计次数，对短暂框定位失配敏感，不等于丢失总帧数。

绑定门槛提高到0.5后，只修坐标的覆盖率为{m('geometry_gate05')['coverage']:.2%}，稳定变化候选{m('geometry_gate05')['stable_id_changes']}、原失败挽救{rescued('geometry_gate05')}。定量效果对绑定门槛敏感；GT绑定也可能存在拥挤场景歧义。

### 置信度如何进入关联，值得优先检查

从B出发，仅提高已绑定有效检测分数，覆盖率由{m('geometry')['coverage']:.2%}升至{m('geometry_confidence')['coverage']:.2%}，稳定ID变化候选由{m('geometry')['stable_id_changes']}降至{m('geometry_confidence')['stable_id_changes']}，固定26事件保ID由{retained('geometry')}升至{retained('geometry_confidence')}。该干预同时改变检测进入高分关联/初始化的资格，以及score-fusion的关联成本；不能进一步拆解成其中某一个机制已被证明。

这不意味着实际运行时把所有YOLO分数拉高。这里借助GT，只提高确认绑定有效目标的分数，未绑定/多余检测分数不变；实际系统没有这份先验，直接提分会引入风险。

### 缺失观测也有独立影响

从B出发，补充未绑定GT观测后，覆盖率升至{m('geometry_complete')['coverage']:.2%}，固定26事件保ID升至{retained('geometry_complete')}。但新增GT观测有高置信度，且可能与保留的原框形成重叠；这仍然是GT辅助干预，不是某个真实检测器可直接达到的效果。它和提分组的差异不能用来精确分配真实系统的因果占比。

## 固定案例给出了不同答案

- GT4树冠案例：只修坐标、或修坐标后提高已有检测分数，固定窗口仍换ID；补足缺失观测或理想GT组可保住原ID。支持观测缺失对这个案例的重要性。
- GT32短时失配：只修坐标组在固定前窗口没有稳定ID，不能称为恢复；修坐标并提高有效框分数后，前后保住同一ID。
- GT53：修坐标并提高有效框分数后保住原ID；仅补框未解决这个固定事件。

![固定案例时间线](oracle_case_timelines.png)

## 理想观测仍不是完美身份追踪

理想组覆盖率为{m('ideal_gt')['coverage']:.2%}，未匹配GT框剩{m('ideal_gt')['unmatched_gt_boxes']}；固定26个事件和原55个失败均在前后三帧窗口保住原ID。稳定ID变化候选为0，限定于连续GT区间。

仍存在{m('ideal_gt')['mixed_predicted_ids']}个跨车辆身份混用候选，详见ideal_identity_mixing_intervals.csv：
'''
    for r in mixed:
        text+=f"\n- 预测ID{r['predicted_id']}匹配GT{r['gt_id']}：帧{r['first_frame']}–{r['last_frame']}，共{r['matched_frames']}帧。"
    text+='''

这些跨GT轨迹转移不一定表现为“同一连续GT内换预测ID”，所以稳定变化为0并不能证明身份完全正确。候选仍需结合原图核实；不将其自动归为GT错误或已确认算法误合并。

## 实验边界与下一步

这是利用GT回答机制问题的离线干预，包含视觉上不可可靠检测的遮挡框；不是实际YOLO11s能实现的性能，也不证明该模型结构不适用。原缓存和配置未修改。GT框并不等于物理完美观测；仍有标注缺口、框误差和评价歧义。

逐帧一对一匹配主IoU0.5，并记录0.3/0.7敏感性。覆盖率与空档、稳定ID变化及混用定义沿用前轮。26个检测定义事件和55个原失败事件保持原分母；55事件是回顾性失败挽救，不能当作总体恢复率。未绑定原检测不能全部称为误检，可能涉及未评估目标或ignore区域；没有正式IDF1/HOTA、官方ignore处理或独立测试集结论。

下一轮应优先用真实检测缓存，受控比较低分关联、分数融合和高分关联门槛，同时检查错误合并；GT4等长缺失事件仍需改善观测完整性并研究重现关联。检测器微调有依据，但先检验分数使用方式，避免直接投入训练后仍无法定位收益来源。外观信息仍可能帮助跨GT身份转移和长缺失后的歧义，尚未实测。

## 复现

```powershell
.venv\\Scripts\\python.exe scripts\\run_detection_oracle.py --data-root D:/BU/601/Datasets
.venv\\Scripts\\python.exe scripts\\report_detection_oracle.py
```

输入为原demo检测缓存、轨迹、UAVDT GT及前轮固定事件CSV。输出目录results/detection_oracle；含每组实际检测输入NPZ、轨迹CSV、逐GT匹配、逐事件结果、协议/输入哈希、汇总JSON和独立HTML报告。可运行scripts/test_detection_oracle.py检查输入干预的约束。
'''
    (out/'REPORT.md').write_text(text,encoding='utf-8')
    tablehtml='<table><tr>'+''.join('<th>'+h+'</th>' for h in head)+'</tr>'+''.join('<tr>'+''.join('<td>'+html.escape(str(v))+'</td>' for v in r)+'</tr>' for r in tab)+'</table>'
    parts=[]; intable=False; code=False
    for line in text.splitlines():
        if line.startswith('|'):
            if not intable: parts.append(tablehtml)
            intable=True; continue
        intable=False
        if line.startswith('```'): parts.append('</pre>' if code else '<pre>'); code=not code; continue
        if code: parts.append(html.escape(line)+'\n'); continue
        if line.startswith('!['):
            filename=line.split('](')[1][:-1]
            parts.append('<img src="data:image/png;base64,'+base64.b64encode((out/filename).read_bytes()).decode()+'">'); continue
        level=len(line)-len(line.lstrip('#'))
        if level: parts.append(f'<h{level}>'+html.escape(line[level:].strip())+f'</h{level}>')
        elif line: parts.append('<p>'+html.escape(line)+'</p>')
    page='''<!doctype html><html lang="zh"><meta charset="utf-8"><title>检测观测质量诊断</title><style>body{font:17px/1.75 'Microsoft YaHei',sans-serif;max-width:1260px;margin:40px auto;padding:0 24px;color:#19344c;background:#f4f7fb}h1{font-size:32px}h2{margin-top:40px;border-bottom:2px solid #dbe4ee;padding-bottom:8px}img{width:100%;height:auto;margin:20px 0}table{border-collapse:collapse;width:100%;font-size:14px;background:white}td,th{border:1px solid #cbd7e3;padding:9px;text-align:left}th{background:#e2ebf5}pre{padding:15px;background:#e2ebf5;white-space:pre-wrap}</style>'''+''.join(parts)+'</html>'
    (out/'report.html').write_text(page,encoding='utf-8')
    print('Generated report and two figures:',out)


if __name__=='__main__': main()
