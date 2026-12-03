"""Render the controlled experiment's figures and standalone Chinese report."""
import argparse
import base64
import csv
import html
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap
from matplotlib.patches import Patch


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--project-root',type=Path,default=Path(__file__).resolve().parents[1])
    p.add_argument('--data-root',type=Path,default=Path('D:/BU/601/Datasets'))
    p.add_argument('--out',type=Path)
    a=p.parse_args(); out=a.out or a.project_root/'results/ablation'
    s=json.loads((out/'summary.json').read_text())
    rs=s['runs']; by={(r['use_byte'],r['track_buffer']):r for r in rs}
    # The case narrative below is a reviewed result, not a generic text template.
    # Stop rather than silently attach this narrative to changed experimental results.
    expected=[(False,30,11246,55,212,3,0,8),(True,30,11729,58,104,7,6,7),
              (False,60,11259,55,216,3,1,8),(True,60,11733,57,103,8,6,7),
              (False,90,11266,57,215,6,1,8),(True,90,11734,57,104,9,7,7)]
    for u,b,matched,changes,gaps,mixed,rescued,retained in expected:
        r=by[u,b]; m=r['metrics']['0.5']
        if (m['matched_gt_boxes'],m['stable_id_changes'],m['bounded_output_gaps'],m['mixed_predicted_ids'],
            r['baseline_failure_rescue'].get('retained_clean',0),r['fixed_detector_events'].get('retained_clean',0)) != (matched,changes,gaps,mixed,rescued,retained):
            raise ValueError('Results changed: update and review the report narrative before regenerating it.')
    plt.rcParams.update({'font.family':'Microsoft YaHei','axes.unicode_minus':False,'font.size':11,
                         'axes.spines.top':False,'axes.spines.right':False,'figure.facecolor':'#f5f8fc',
                         'axes.facecolor':'white','axes.labelcolor':'#19344c','text.color':'#19344c'})
    fig,axes=plt.subplots(2,2,figsize=(12,8))
    plots=[('coverage','GT框覆盖率（%，越高越好）',100),
           ('bounded_output_gaps','前后均有输出的空档数（越低越好）',1),
           ('stable_id_changes','稳定ID变化候选数（诊断指标）',1),
           ('mixed_predicted_ids','身份混用候选ID数（需人工复核）',1)]
    for ax,(key,title,scale) in zip(axes.flat,plots):
        for u,color,label in [(False,'#3766aa','低分关联关闭'),(True,'#009c8b','低分关联开启')]:
            vals=[by[u,b]['metrics']['0.5'][key]*scale for b in (30,60,90)]
            ax.plot([30,60,90],vals,'o-',lw=2.5,color=color,label=label)
            for x,y in zip((30,60,90),vals):
                ax.annotate(f'{y:.2f}' if scale==100 else str(y),(x,y),xytext=(0,9 if u else -17),textcoords='offset points',ha='center',color=color,fontsize=10)
        ax.set_title(title,loc='left',fontsize=12,pad=16)
        ax.set_xticks([30,60,90]); ax.set_xlabel('轨迹保留时间（帧）')
        ax.margins(y=.25,x=.1); ax.grid(axis='y',alpha=.15)
    axes[0,0].legend(loc='best',fontsize=10)
    fig.suptitle('OC-SORT：输出连续性与身份一致性需要分别判断',fontsize=19,x=.06,ha='left')
    fig.text(.06,.915,'固定600帧、同一份YOLO检测、其余参数不变；IoU ≥ 0.5',fontsize=11,color='#53677e')
    fig.text(.06,.015,'训练片段的探索性诊断；ID变化与混用候选均不是官方IDSW或已确认错误。',fontsize=10,color='#53677e')
    fig.subplots_adjust(top=.84,hspace=.55,wspace=.3,bottom=.11)
    fig.savefig(out/'ablation_overview.png',dpi=160); plt.close(fig)

    with (out/'matched_gt_ids.csv').open(encoding='utf-8-sig') as f: matched=list(csv.DictReader(f))
    lookup={(int(r['frame']),int(r['gt_id'])):r for r in matched}
    cmap=ListedColormap(['#dce3ec','#009c8b','#e16b53','#2c4058'])
    cases=[(4,1,160,30,32,'GT4：延长保留时间，仍未恢复原ID'),
           (32,300,350,329,331,'GT32：短时关联问题仍然存在'),
           (53,120,200,138,140,'GT53：低分关联挽救的一个既有失败案例')]
    fig,axes=plt.subplots(3,1,figsize=(13,8.5))
    for ax,(g,start,end,prea,preb,title) in zip(axes,cases):
        data=[]
        for r in rs:
            name=r['config']; anchor=[int(lookup.get((f,g),{}).get(name,0)) for f in range(prea,preb+1)]
            old=anchor[0] if anchor[0] and len(set(anchor))==1 else 0
            row=[]
            for f in range(start,end+1):
                rec=lookup.get((f,g))
                ident=int(rec[name]) if rec else 0
                row.append(3 if rec is None else 0 if not ident else 1 if old and ident==old else 2)
            data.append(row)
        ax.imshow(data,cmap=cmap,vmin=0,vmax=3,interpolation='nearest',aspect='auto',extent=(start-.5,end+.5,5.5,-.5))
        ax.set_yticks(range(6),[f'低分{"开" if r["use_byte"] else "关"} / {r["track_buffer"]}帧' for r in rs])
        ax.set_title(title,loc='left',fontsize=12,pad=9); ax.set_xlabel('帧号')
        for yy in np.arange(.5,5.5,1): ax.axhline(yy,color='white',lw=1.5)
    fig.suptitle('固定案例时间线：匹配到同一原ID，还是换了ID？',fontsize=18,x=.13,ha='left')
    fig.legend(handles=[Patch(color=cmap(i),label=t) for i,t in enumerate(['无匹配轨迹','与事件前原ID相同','匹配到其他ID','无有效GT'])],loc='lower center',ncol=4,frameon=False)
    fig.subplots_adjust(top=.9,bottom=.1,left=.13,right=.98,hspace=.65)
    fig.savefig(out/'case_timelines.png',dpi=160); plt.close(fig)

    audit=json.loads((out/'gt4_association_audit.json').read_text())
    font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',19)
    raw=Image.open(a.data_root/'UAV-benchmark-M/M1306/img000114.jpg').convert('RGB')
    canvas=Image.new('RGB',(1500,560),'#142638'); dd=ImageDraw.Draw(canvas)
    for j,r in enumerate([v for v in audit if v['config'].endswith('buf90')]):
        entries=[c for c in r['cost_checks'] if c['frame']==114]
        motion=next(c for c in entries if c['stage']=='motion_association')
        im=raw.copy(); d=ImageDraw.Draw(im)
        d.rectangle(tuple(motion['target_gt_box']),outline='#00ff66',width=3)
        d.rectangle(tuple(motion['old_predicted_box']),outline='#ff6644',width=3)
        crop=im.crop((740,120,925,260)).resize((666,504),Image.Resampling.LANCZOS)
        canvas.paste(crop,(j*750+20,48))
        dd.text((j*750+20,10),f'{r["config"]} | frame 114 | ID11 still LOST',font=font,fill='white')
        # Put cost text on a solid panel below the image rather than over the evidence.
        dd.rectangle((j*750+20,456,j*750+730,552),fill='#142638')
        dd.text((j*750+30,464),f'Green: GT4   Red: predicted position of old ID11',font=font,fill='white')
        dd.text((j*750+30,492),f'Motion cost {motion["association_cost"]:.3f} > gate 0.800',font=font,fill='white')
        ocr=next(c for c in entries if c['stage']=='last_observation_recovery')
        dd.text((j*750+30,520),f'Last-observation cost {ocr["association_cost"]:.3f} > gate 0.800',font=font,fill='white')
    canvas.save(out/'gt4_prediction_audit.png')

    headers=['低分关联','保留帧数','GT覆盖率','输出空档','稳定ID变化','混用候选ID','挽救原失败/55','固定事件保ID/26']
    table=[]
    for r in rs:
        m=r['metrics']['0.5']
        table.append(['开' if r['use_byte'] else '关',r['track_buffer'],f'{m["coverage"]:.2%}',m['bounded_output_gaps'],m['stable_id_changes'],m['mixed_predicted_ids'],r['baseline_failure_rescue'].get('retained_clean',0),r['fixed_detector_events'].get('retained_clean',0)])
    mdtable='| '+' | '.join(headers)+' |\n| '+' | '.join(['---']*len(headers))+' |\n'+''.join('| '+' | '.join(map(str,row))+' |\n' for row in table)
    text='''# OC-SORT 控制变量实验

## 实验问题与设计

在相同600帧、相同检测缓存和相同评价规则下，分别改变低置信度检测关联与轨迹保留时间，观察输出断连与身份连续性。

2×3全因子设计：`use_byte=False/True` × `track_buffer=30/60/90`（30FPS下约1/2/3秒）。其余OC-SORT参数、检测框、分数、类别、帧顺序全部不变。正式运行前写出protocol.json并固定26个检测定义事件；原55个失败事件用于回顾性挽救分析。缓存、GT和实现文件保留SHA256。基线回放与原CSV完全一致；未修改原默认配置。

## 结果

'''+mdtable+'''
![控制变量结果](ablation_overview.png)

**开启低分关联，对输出连续性的影响明显大于单纯延长buffer。** 在30帧buffer下，未匹配GT框从2717降到2234（减少483，17.8%）；GT覆盖率增加3.46个百分点；输出空档从212降到104（减少50.9%）。相邻GT帧链接失败从2988降到2412，减少19.3%。

仅把buffer从30增加到90、保持低分关联关闭时，未匹配GT框只减少20（0.74%），覆盖率增加0.14个百分点；输出空档从212变为215，稳定ID变化55变57，混用候选ID3变6。延长到60帧也没有明显整体改善。开启低分关联后再延长buffer，额外覆盖收益更小。

**输出连续性的收益没有转化为已证实的整体身份收益。** 30帧buffer下，稳定ID变化55变58，混用候选ID3变7。更多可见输出本身会暴露更多ID变化，所以不能仅凭58判断算法全面变差；但同样不能用覆盖率宣称身份关联改善。

## 固定分母检查

- 26个输入检测定义事件：GT连续，至少3帧没有≥0.25高分匹配检测，前后各连续3帧有高分检测；各配置使用完全相同的事件。保留同一稳定ID且事件窗口未发现身份混用的事件，从8/26变为7/26。其余事件包括前后无稳定输出，全部保留在分母内。该小样本不支持“低分关联改善了遮挡后身份恢复”的结论。
- 55个原基线稳定ID变化事件：仅开启低分关联挽救6/55；仅延长buffer到60或90帧挽救1/55；两者结合最多挽救7/55。这是回顾性失败挽救，不能当作总体恢复率，也不代表其他事件没有退化。
- GT53是被低分关联挽救的一个示例，见时间线；GT4和GT32是上一轮已选定的失败案例，六组配置均未在固定前后窗口保住原ID。

![固定案例时间线](case_timelines.png)

## GT4：修正“延长buffer就能解决”的假设

buffer=90时，帧114旧ID11确实还处于lost，未被删除，但车辆仍以新ID重现。因此，过期是原配置中的一个限制，却不是这个案例的充分解释。

记录实际关联矩阵发现：低分关闭/buffer90时，帧114目标检测与GT的IoU为0.777，分数0.403，检测质量足以进入高分候选。旧轨迹运动关联成本1.022、末次观测恢复成本1.000，均高于0.8的匹配门槛；低分开启时分别为1.070和1.000。旧轨迹预测位置已经偏离实际车辆。

这直接支持“旧轨迹即使仍被保留，也因空间不一致无法关联”的解释。尚不能由此断言偏差仅来自速度模型，相机运动、观测误差与遮挡期间真实运动都可能参与。

![GT4关联位置审计](gt4_prediction_audit.png)

## 指标定义与适用范围

- 有效GT共13,963框、52个ID；逐帧一对一匹配，主IoU≥0.5，另报告0.3/0.7敏感性。低分关联对覆盖率的正向作用在三个门槛下均存在。
- 输出空档：同一GT连续存在、前后都有匹配轨迹，但中间至少一帧没有匹配轨迹。纯换ID而没有空帧不算输出空档；无输出覆盖损失另行统计。
- 稳定ID变化：相邻连续匹配段各≥3帧，ID不同，且跨段GT连续。这是自定义诊断，非官方IDSW。
- 相邻链接失败：固定13,907对连续GT帧中，任一端无匹配轨迹或两端ID不同。它偏重覆盖率，不能替代身份指标。
- 身份混用候选：一个预测ID分别匹配至少两个GT ID，且每个GT≥3帧。可能包括框定位/重叠造成的匹配歧义，未经人工复核，不称为已确认错误合并。
- 固定事件保ID要求前后三帧分别稳定、非零且ID相同；事件窗口中该ID不得与另一GT匹配≥3帧。没有稳定输出不算成功。
- 所有结论限定于M1306训练片段，未做自然遮挡逐事件确认、官方ignore-region预处理、正式IDF1/HOTA或独立测试集验证。无多片段统计推断，不能推广为总体排名。

## 下一步决策

不把buffer90当作修复方案。保留buffer30作为参照，将低分关联视为改善输出连续性的候选组件，同时检查混用风险。下一轮优先针对GT4/GT32审计框变化、关联门槛和预测漂移，再引入外观或相机运动补偿；在独立片段上验证身份收益后才能确定最终配置。

## 复现与文件

工程根目录运行：

```powershell
.venv\\Scripts\\python.exe scripts\\run_ablation.py --data-root D:/BU/601/Datasets
```

脚本自动运行六组实验、GT4关联审计并生成报告。前置输入包括原demo缓存/轨迹和上一轮failure_analysis/stable_id_changes.csv。依赖现有demo环境及matplotlib，无需重新检测、训练或额外下载。

`metrics.csv`为完整主指标，`controlled_effects.csv`为成对单变量差值；`fixed_detector_event_outcomes.csv`和`baseline_failure_rescue.csv`包含逐事件结果；六份tracks.csv与matched_gt_ids.csv用于复查；protocol.json包含固定参数和输入指纹；gt4_association_audit.json记录真实关联成本及旧轨迹状态。
'''
    (out/'REPORT.md').write_text(text,encoding='utf-8')
    # Standalone HTML: all figures embedded; only simple Markdown patterns used here.
    def table_html():
        return '<table><tr>'+''.join('<th>'+h+'</th>' for h in headers)+'</tr>'+''.join('<tr>'+''.join('<td>'+html.escape(str(v))+'</td>' for v in row)+'</tr>' for row in table)+'</table>'
    lines=[]; in_code=False; in_table=False
    for line in text.splitlines():
        if line.startswith('|'):
            if not in_table: lines.append(table_html())
            in_table=True; continue
        in_table=False
        if line.startswith('```'):
            lines.append('</pre>' if in_code else '<pre>'); in_code=not in_code; continue
        if in_code: lines.append(html.escape(line)+'\n'); continue
        if line.startswith('!['):
            filename=line.split('](')[1][:-1]
            data=base64.b64encode((out/filename).read_bytes()).decode()
            lines.append(f'<img src="data:image/png;base64,{data}">'); continue
        level=len(line)-len(line.lstrip('#'))
        if level: lines.append(f'<h{level}>'+html.escape(line[level:].strip())+f'</h{level}>')
        elif line: lines.append('<p>'+html.escape(line).replace('**','').replace('`','')+'</p>')
    page='''<!doctype html><html lang="zh"><meta charset="utf-8"><title>OC-SORT控制变量实验</title><style>body{font:17px/1.75 'Microsoft YaHei',sans-serif;max-width:1240px;margin:40px auto;padding:0 26px;background:#f5f8fc;color:#19344c}h1{font-size:32px}h2{margin-top:40px;border-bottom:2px solid #dce5ee;padding-bottom:8px}img{max-width:100%;height:auto;margin:20px 0}table{border-collapse:collapse;width:100%;background:white;font-size:15px}td,th{padding:10px;border:1px solid #d5dfe9;text-align:left}th{background:#e6edf6}pre{padding:18px;background:#e6edf6;white-space:pre-wrap}</style>'''+''.join(lines)+'</html>'
    (out/'report.html').write_text(page,encoding='utf-8')
    print('Report and three figures generated:',out)


if __name__=='__main__': main()
