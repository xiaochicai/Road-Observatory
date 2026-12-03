const english = {
  "等待处理": "Queued",
  "分析中": "Tracking",
  "视频转码中": "Encoding",
  "已完成": "Completed",
  "失败": "Failed",
  "操作失败，请稍后重试": "The operation failed. Please try again.",
  "还没有任务。创建一个任务，开始分析第一段道路视频。": "No tasks yet. Create a task to analyze your first road video.",
  "任务名称": "Task name",
  "追踪器": "Tracker",
  "状态": "Status",
  "累计追踪 ID": "Unique track IDs",
  "创建时间": "Created",
  "查看 →": "View →",
  "任务详情": "Task details",
  "概览": "Overview",
  "创建任务": "New task",
  "结果中心": "Results",
  "模型与追踪器": "Models and trackers",
  "每一次观察，都有所积累。": "Road video analysis",
  "在这里查看任务状态，继续你的道路视频分析。": "Check task progress and review your results.",
  "＋ 创建新任务": "＋ New task",
  "从视频到轨迹": "Video tracking",
  "把道路影像，转化为可查看的结果。": "Track vehicles in road footage.",
  "选择 YOLO 模型与追踪器，自动生成车辆目标框、追踪编号与运动轨迹。": "Choose a YOLO model and tracker to generate bounding boxes, track IDs, and trajectories.",
  "本机 GPU 运算 · 历史结果独立保存": "Local GPU processing · Results saved per task",
  "全部任务": "All tasks",
  "累计创建的分析任务": "Total analysis tasks",
  "处理中": "In progress",
  "后台按顺序执行": "Tasks run in order",
  "结果可播放与下载": "Results ready to play and download",
  "失败任务": "Failed tasks",
  "详情中查看原因": "See task details",
  "近期任务": "Recent tasks",
  "查看全部 →": "View all →",
  "每项任务的结果独立保存，随时回看与下载。": "Review or download the results of each task.",
  "任务档案": "Task archive",
  "全部状态": "All statuses",
  "创建分析任务": "Create an analysis task",
  "上传道路视频，选择本次分析所使用的模型与追踪器。": "Upload a road video and select a model and tracker.",
  "任务配置": "Task settings",
  "例如：道路巡检 · 无人机航拍": "For example, drone road survey",
  "道路视频": "Road video",
  "选择一段本机视频": "Choose a local video",
  "MP4 / AVI / MOV / MKV · 最大 8GB": "MP4 / AVI / MOV / MKV · Up to 8 GB",
  "YOLO 检测模型": "YOLO detection model",
  "（未验证）": " (unverified)",
  "目标追踪器": "Vehicle tracker",
  "结果将包含车辆目标框、类别、追踪 ID 和最近 30 帧轨迹。累计数量按追踪 ID 去重。": "Results include vehicle boxes, classes, track IDs, and trails for the last 30 frames. Totals count unique track IDs.",
  "计数线（选填）": "Counting line (optional)",
  "输入 x1,y1,x2,y2，坐标为画面宽高比例。建议用于固定或稳定视角。": "Enter x1,y1,x2,y2 as relative image coordinates. Use footage with a fixed or stable viewpoint.",
  "开始分析 →": "Start analysis →",
  "任务将在本机执行": "Processing runs on this computer.",
  "一次清晰的处理流程": "Processing steps",
  "01 / 上传道路视频": "01 / Upload a road video",
  "视频保存在本机，不会上传到云端。": "The video stays on this computer.",
  "02 / 检测与追踪": "02 / Detect and track",
  "GPU 逐帧检测车辆，再由选定的 Tracker 关联身份。": "YOLO detects vehicles frame by frame, and the selected tracker associates their identities.",
  "03 / 查看分析结果": "03 / Review the results",
  "结果视频、轨迹表与统计摘要统一归档。": "The result video, tracks, and summary are saved together.",
  "管理本地分析资源，为下一次任务做好准备。": "Manage the local models and trackers used for analysis.",
  "YOLO 模型": "YOLO models",
  "YOLO 检测权重 · .pt": "YOLO weights · .pt",
  "可用": "Ready",
  "待运行验证": "Pending validation",
  "已集成 · 可在创建任务时选择": "Built in · Available when creating a task",
  "仅保存文件，未执行上传代码": "File stored for manual integration",
  "待适配": "Pending integration",
  "导入新资源": "Import a resource",
  "资源类型": "Resource type",
  "YOLO 模型权重（.pt）": "YOLO model weights (.pt)",
  "Tracker 文件（.py / .zip）": "Tracker file (.py / .zip)",
  "显示名称": "Display name",
  "可选，默认使用文件名": "Optional. Defaults to the file name.",
  "选择文件": "Choose a file",
  "Tracker 上传后标记为待适配，本期不会自动接入运行。请仅导入可信来源的 YOLO 权重。": "Uploaded tracker files require manual integration. Import YOLO weights from trusted sources only.",
  "上传资源": "Upload resource",
  "资源已保存": "Resource saved",
  "创建于": "Created",
  "返回结果中心": "Back to results",
  "分析状态": "Analysis status",
  "待读取": "Unknown total",
  "等待前面的任务完成": "Waiting for earlier tasks to finish",
  "最后处理画面车辆数": "Vehicles in the last processed frame",
  "视频时长": "Video duration",
  "处理耗时": "Processing time",
  "下载结果视频": "Download result video",
  "下载轨迹 CSV": "Download tracks CSV",
  "下载标准轨迹 CSV": "Download standard tracks CSV",
  "下载统计 JSON": "Download summary JSON",
  "运行设备": "Device",
  "分类追踪数": "Track counts by class",
  "累计追踪 ID 用于展示跟踪结果，不等于准确的独立车辆数。遮挡、无人机移动和跟踪中断可能造成重复计数。结果视频不含音频。": "Unique track IDs can overcount vehicles due to occlusion, camera motion, or track breaks. Result videos are silent.",
  "计数线交通统计": "Line-crossing statistics",
  "统计基于画面中的车辆框中心。镜头移动、漏检和 ID 切换可能影响结果。每个追踪 ID 每个方向最多计一次。": "Crossings use vehicle box centers. Camera motion, missed detections, and ID switches can affect counts. Each track ID is counted once per direction.",
  "视频秒数": "Video time (s)",
  "左 → 右": "Left → right",
  "左 → 右（辆/分）": "Left → right (veh/min)",
  "右 → 左": "Right → left",
  "右 → 左（辆/分）": "Right → left (veh/min)",
  "下载交通统计 JSON": "Download traffic JSON",
  "下载轨迹点 CSV": "Download trajectory points CSV",
  "下载轨迹时长 CSV": "Download trajectory durations CSV",
  "上传完成，正在检查视频…": "Upload complete. Checking the video…",
  "创建失败": "Could not create the task",
  "上传失败，请检查本机服务": "Upload failed. Check the local service.",
  "道路观察": "Road Observatory",
  "工作空间": "Workspace",
  "本机运行 · 数据本地保存": "Local processing · Local storage",
  "道路观察 / 本地视频分析平台": "Road Observatory / Local video analysis",
  "所有分析均在本机完成": "All analysis runs on this computer",
  "道路观察 · 本机车辆分析平台": "Road Observatory · Local vehicle analysis",
  "语言": "Language",
  "YOLO11s · 预训练": "YOLO11s · Pretrained",
  "服务停止导致任务中断，请重新创建任务": "The service stopped before this task finished. Create a new task to retry.",
  "不允许跨站请求": "Cross-site requests are blocked.",
  "文件超过 8GB 限制": "The file exceeds the 8 GB limit.",
  "请选择文件和资源类型": "Choose a file and resource type.",
  "模型请上传 .pt；追踪器请上传 .zip 或 .py": "Choose a .pt file for a model or a .zip or .py file for a tracker.",
  "任务不存在": "Task not found.",
  "请上传视频并选择有效模型和追踪器": "Upload a video and choose a valid model and tracker.",
  "计数线需要四个 0–1 坐标，且两个端点不能相同": "Enter four coordinates from 0 to 1 and choose two distinct endpoints.",
  "视频无法解码，请使用可播放的视频文件": "The video could not be decoded. Choose a playable video file.",
  "结果尚不可用": "Results are not available yet.",
  "当前仅支持 YOLO 目标检测权重": "Only YOLO object detection weights are supported.",
  "模型未包含受支持的车辆类别，请使用包含 car/bus/truck/vehicle 等类别的检测模型": "Choose a model with supported vehicle classes such as car, bus, truck, or vehicle.",
  "无法创建输出视频": "Could not create the output video.",
  "视频没有可读取帧": "The video contains no readable frames.",
  "结果视频转码失败：": "Could not encode the result video. Details: "
};

let language = 'en';
try { if (localStorage.getItem('road-observatory-language') === 'zh') language = 'zh'; } catch {}
const chinese = {
  'WORKSPACE OVERVIEW': '工作空间概览', 'ANALYSIS ARCHIVE': '分析档案',
  'NEW ANALYSIS': '新分析', 'MODEL LIBRARY': '模型库', 'TASK DETAILS': '任务详情',
  'HOW IT WORKS': '操作流程',
};
function tr(message) {
  const catalog = language === 'en' ? english : chinese;
  return Object.hasOwn(catalog, message) ? catalog[message] : message;
}

function localizeError(message) {
  if (typeof message !== 'string') return message;
  const encodingPrefix = '结果视频转码失败：';
  if (message.startsWith(encodingPrefix)) return tr(encodingPrefix) + message.slice(encodingPrefix.length);
  return tr(message);
}

function progressText(task) {
  const percent = Math.floor(task.progress);
  const total = task.total_frames || tr('待读取');
  const detail = language === 'zh'
    ? `${percent}% · 已处理 ${task.frames} / ${total} 帧`
    : `${percent}% · ${task.frames} / ${total} frames processed`;
  return task.status === 'queued' ? `${detail} · ${tr('等待前面的任务完成')}` : detail;
}

function crossingsText(traffic) {
  const left = traffic.by_direction.negative_to_positive;
  const right = traffic.by_direction.positive_to_negative;
  return language === 'zh'
    ? `共 ${traffic.crossing_count} 次过线。顺计数线箭头看，左 → 右 ${left} 次，右 → 左 ${right} 次。`
    : `${traffic.crossing_count} crossings. Facing along the counting-line arrow, ${left} left to right and ${right} right to left.`;
}

function applyLanguage() {
  document.documentElement.lang = language === 'zh' ? 'zh-CN' : 'en';
  document.title = tr('道路观察 · 本机车辆分析平台');
  document.querySelectorAll('[data-label]').forEach(node => { node.textContent = tr(node.dataset.label); });
  $('#language-select').value = language;
}
const $=s=>document.querySelector(s);let tasks=[],resources=[],timer=null,activePage='dashboard',resultFilter='all';
const statusNames=()=>({queued:tr('等待处理'),running:tr('分析中'),encoding:tr('视频转码中'),completed:tr('已完成'),failed:tr('失败')});
const esc=x=>String(x??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const date=x=>new Date(x).toLocaleString(language==='zh'?'zh-CN':'en-US',{hour12:false});
function toast(text){$('#toast').textContent=text;$('#toast').hidden=false;setTimeout(()=>$('#toast').hidden=true,6000)}
async function api(url,options={}){let res=await fetch(url,options);let data=await res.json();if(!res.ok){throw Error(localizeError(data.error)||tr('操作失败，请稍后重试'))}return data}
document.querySelectorAll('[data-page]').forEach(b=>b.onclick=()=>go(b.dataset.page));
function heading(eyebrow,title,sub,action=''){return `<div class="heading"><div><span class="eyebrow">${eyebrow}</span><h1>${title}</h1><p class="muted">${sub}</p></div>${action}</div>`}
function badge(s){return `<span class="badge ${esc(s)}">${statusNames()[s]||esc(s)}</span>`}
const trackerLabels = {bytetrack: 'ByteTrack', ocsort: 'OC-SORT', tracktrack: 'TrackTrack'};
function table(rows){if(!rows.length)return `<div class="empty">${tr("还没有任务。创建一个任务，开始分析第一段道路视频。")}</div>`;return `<div class="table-wrap"><table><thead><tr><th>${tr("任务名称")}</th><th>${tr("追踪器")}</th><th>${tr("状态")}</th><th>${tr("累计追踪 ID")}</th><th>${tr("创建时间")}</th><th></th></tr></thead><tbody>${rows.map(t=>`<tr><td><strong>${esc(t.name)}</strong><br><small class="muted">${esc(t.id.slice(0,8))}</small></td><td>${trackerLabels[t.tracker] || '—'}</td><td>${badge(t.status)}${['running','encoding'].includes(t.status)?` <small>${Math.floor(t.progress)}%</small>`:''}</td><td>${t.unique_count}</td><td>${date(t.created_at)}</td><td><a href="#task/${t.id}">${tr("查看 →")}</a></td></tr>`).join('')}</tbody></table></div>`}
async function load(){[tasks,resources]=await Promise.all([api('/api/tasks'),api('/api/resources')])}
function updateBreadcrumb() {
  const labels = {dashboard:'概览', create:'创建任务', results:'结果中心', resources:'模型与追踪器'};
  $('#breadcrumb').textContent = tr(activePage.startsWith('task/') ? '任务详情' : (labels[activePage] || '概览'));
}

async function go(page){clearInterval(timer);activePage=page;location.hash=page;document.querySelectorAll('[data-page]').forEach(b=>b.classList.toggle('active',b.dataset.page===(page.startsWith('task/')?'results':page)));updateBreadcrumb();try{await load();await render();if(page==='dashboard'||page==='results'||page.startsWith('task/'))timer=setInterval(async()=>{try{await load();await render(true)}catch(e){toast(e.message)}},3000)}catch(e){toast(e.message)}}
window.addEventListener('hashchange',()=>{if(location.hash.slice(1)!==activePage)go(location.hash.slice(1))});
async function render(poll=false){const content=$('#content');if(activePage==='dashboard'){content.innerHTML=heading(tr('WORKSPACE OVERVIEW'),tr('每一次观察，都有所积累。'),tr('在这里查看任务状态，继续你的道路视频分析。'),`<button class="primary" onclick="go('create')">${tr("＋ 创建新任务")}</button>`)+`<div class="hero"><span class="eyebrow">${tr("从视频到轨迹")}</span><h2>${tr("把道路影像，转化为可查看的结果。")}</h2><p>${tr("选择 YOLO 模型与追踪器，自动生成车辆目标框、追踪编号与运动轨迹。")}</p><span class="small muted">${tr("本机 GPU 运算 · 历史结果独立保存")}</span></div><div class="cards">${[[tr('全部任务'),tasks.length,tr('累计创建的分析任务')],[tr('处理中'),tasks.filter(t=>['running','queued','encoding'].includes(t.status)).length,tr('后台按顺序执行')],[tr('已完成'),tasks.filter(t=>t.status==='completed').length,tr('结果可播放与下载')],[tr('失败任务'),tasks.filter(t=>t.status==='failed').length,tr('详情中查看原因')]].map(([a,b,c])=>`<div class="card"><span>${a}</span><strong>${b}</strong><small>${c}</small></div>`).join('')}</div><section class="panel"><div class="panel-title"><h3>${tr("近期任务")}</h3><a href="#results">${tr("查看全部 →")}</a></div>${table(tasks.slice(0,6))}</section>`}
else if(activePage==='results'){content.innerHTML=heading(tr('ANALYSIS ARCHIVE'),tr('结果中心'),tr('每项任务的结果独立保存，随时回看与下载。'))+`<div class="panel"><div class="panel-title"><h3>${tr('任务档案')} · ${tasks.length}</h3><select id="filter" style="width:160px;margin:0"><option value="all">${tr("全部状态")}</option><option value="completed">${tr("已完成")}</option><option value="running">${tr("处理中")}</option><option value="failed">${tr("失败")}</option></select></div><div id="task-table">${table(tasks)}</div></div>`;$('#filter').value=resultFilter;const applyFilter=()=>{$('#task-table').innerHTML=table(tasks.filter(t=>resultFilter==='all'||(resultFilter==='running'?['queued','running','encoding'].includes(t.status):t.status===resultFilter)))};$('#filter').onchange=e=>{resultFilter=e.target.value;applyFilter()};applyFilter()}
else if(activePage==='create'){content.innerHTML=heading(tr('NEW ANALYSIS'),tr('创建分析任务'),tr('上传道路视频，选择本次分析所使用的模型与追踪器。'))+`<div class="form-layout"><form id="task-form" class="panel" style="margin-top:0"><h3>${tr("任务配置")}</h3><label>${tr("任务名称")}<input name="name" maxlength="200" placeholder="${tr("例如：道路巡检 · 无人机航拍")}" required></label><label>${tr("道路视频")}</label><div class="drop-zone"><strong>${tr("选择一段本机视频")}</strong><p class="muted small">${tr("MP4 / AVI / MOV / MKV · 最大 8GB")}</p><input name="file" type="file" accept=".mp4,.avi,.mov,.mkv" required></div><div class="form-grid"><label>${tr("YOLO 检测模型")}<select name="model">${resources.filter(r=>r.kind==='model').map(r=>`<option value="${esc(r.id)}">${esc(r.id==='yolo11s' ? tr('YOLO11s · 预训练') : r.name)}${r.ready?'':tr('（未验证）')}</option>`).join('')}</select></label><label>${tr("目标追踪器")}<select name="tracker"><option value="bytetrack">ByteTrack</option><option value="ocsort">OC-SORT</option><option value="tracktrack">TrackTrack</option></select></label></div><div class="note">${tr("结果将包含车辆目标框、类别、追踪 ID 和最近 30 帧轨迹。累计数量按追踪 ID 去重。")}</div><label>${tr("计数线（选填）")}<input name="counting_line" placeholder="0.15,0.55,0.85,0.55"><small class="muted">${tr("输入 x1,y1,x2,y2，坐标为画面宽高比例。建议用于固定或稳定视角。")}</small></label><div class="form-actions"><button class="primary" type="submit">${tr("开始分析 →")}</button><span id="upload-status" class="muted small">${tr("任务将在本机执行")}</span></div><div class="progress" id="upload-bar" hidden><div></div></div></form><section class="panel" style="margin-top:0"><span class="eyebrow">${tr('HOW IT WORKS')}</span><h3 style="margin-top:16px">${tr("一次清晰的处理流程")}</h3><p>${tr("01 / 上传道路视频")}</p><p class="muted small">${tr("视频保存在本机，不会上传到云端。")}</p><p>${tr("02 / 检测与追踪")}</p><p class="muted small">${tr("GPU 逐帧检测车辆，再由选定的 Tracker 关联身份。")}</p><p>${tr("03 / 查看分析结果")}</p><p class="muted small">${tr("结果视频、轨迹表与统计摘要统一归档。")}</p></section></div>`;$('#task-form').onsubmit=uploadTask}
else if(activePage==='resources'){content.innerHTML=heading(tr('MODEL LIBRARY'),tr('模型与追踪器'),tr('管理本地分析资源，为下一次任务做好准备。'))+`<div class="resource-grid"><section class="panel" style="margin-top:0"><h3>${tr("YOLO 模型")}</h3>${resources.filter(r=>r.kind==='model').map(r=>`<div class="resource"><div><strong>${esc(r.id==='yolo11s' ? tr('YOLO11s · 预训练') : r.name)}</strong><small>${tr("YOLO 检测权重 · .pt")}</small></div><span class="badge ${r.ready?'completed':''}">${r.ready?tr('可用'):tr('待运行验证')}</span></div>`).join('')}</section><section class="panel" style="margin-top:0"><h3>${tr("目标追踪器")}</h3>${Object.values(trackerLabels).map(n=>`<div class="resource"><div><strong>${n}</strong><small>${tr("已集成 · 可在创建任务时选择")}</small></div><span class="badge completed">${tr("可用")}</span></div>`).join('')}${resources.filter(r=>r.kind==='tracker').map(r=>`<div class="resource"><div><strong>${esc(r.id==='yolo11s' ? tr('YOLO11s · 预训练') : r.name)}</strong><small>${tr("仅保存文件，未执行上传代码")}</small></div><span class="badge">${tr("待适配")}</span></div>`).join('')}</section></div><form class="panel" id="resource-form"><h3>${tr("导入新资源")}</h3><div class="form-grid"><label>${tr("资源类型")}<select name="kind"><option value="model">${tr("YOLO 模型权重（.pt）")}</option><option value="tracker">${tr("Tracker 文件（.py / .zip）")}</option></select></label><label>${tr("显示名称")}<input name="name" maxlength="200" placeholder="${tr("可选，默认使用文件名")}"></label></div><label>${tr("选择文件")}<input type="file" name="file" accept=".pt,.py,.zip" required></label><p class="muted small">${tr("Tracker 上传后标记为待适配，本期不会自动接入运行。请仅导入可信来源的 YOLO 权重。")}</p><button class="primary" type="submit">${tr("上传资源")}</button></form>`;$('#resource-form').onsubmit=async e=>{e.preventDefault();const b=e.target.querySelector('button[type=submit]');b.disabled=true;$('#language-select').disabled=true;try{await api('/api/resources',{method:'POST',body:new FormData(e.target)});toast(tr('资源已保存'));go('resources')}catch(err){toast(err.message);b.disabled=false}finally{$('#language-select').disabled=false}}}
else if(activePage.startsWith('task/')){const t=await api('/api/tasks/'+activePage.split('/')[1]);const previous=$('#result-video');if(poll&&previous&&t.status==='completed')return;let base=`/api/tasks/${t.id}/files/`;content.innerHTML=heading(tr('TASK DETAILS'),esc(t.name),`${tr(tr('创建于'))} ${date(t.created_at)} · ${trackerLabels[t.tracker] || '—'}`,`<button class="secondary" onclick="go('results')">${tr("返回结果中心")}</button>`)+`<section class="panel"><div class="panel-title"><h3>${tr("分析状态")}</h3>${badge(t.status)}</div><div class="progress"><div style="width:${t.progress}%"></div></div><p class="muted small">${progressText(t)}</p><div class="stats-inline"><div><strong>${t.unique_count}</strong><span>${tr("累计追踪 ID")}</span></div><div><strong>${t.current_count}</strong><span>${tr("最后处理画面车辆数")}</span></div>${t.stats?`<div><strong>${Math.round(t.stats.duration_seconds)}s</strong><span>${tr("视频时长")}</span></div><div><strong>${t.stats.processing_seconds}s</strong><span>${tr("处理耗时")}</span></div>`:''}</div>${t.error?`<div class="error">${esc(localizeError(t.error))}</div>`:''}${t.status==='completed'?`<div class="video-frame"><video id="result-video" controls preload="metadata" poster="${base}preview.jpg" src="${base}result.mp4"></video></div><div class="form-actions"><a class="primary" href="${base}result.mp4?download=1">${tr("下载结果视频")}</a><a class="secondary" href="${base}tracks.csv?download=1">${tr("下载轨迹 CSV")}</a>${t.stats?.standard_tracks?`<a class="secondary" href="${base}tracks_standard.csv?download=1">${tr("下载标准轨迹 CSV")}</a>`:''}<a class="secondary" href="${base}summary.json?download=1&lang=${language}">${tr("下载统计 JSON")}</a></div><p class="muted small" style="margin-top:20px">${tr('运行设备')}：${esc(t.stats?.device)} · ${esc((t.stats?.model_label_key === 'model.yolo11s' || t.stats?.model === 'YOLO11s · 预训练') ? tr('YOLO11s · 预训练') : t.stats?.model)} · ${tr('分类追踪数')}：${esc(JSON.stringify(t.stats?.classes))}</p>`:''}${trafficPanel(t.stats?.traffic, base)}<div class="note" style="margin-top:22px">${tr("累计追踪 ID 用于展示跟踪结果，不等于准确的独立车辆数。遮挡、无人机移动和跟踪中断可能造成重复计数。结果视频不含音频。")}</div></section>`}
else{activePage='dashboard';await render()}}

function trafficPanel(traffic, base) {
  if (!traffic) return '';
  const directions = ['negative_to_positive', 'positive_to_negative'];
  const rows = traffic.flow.map(bin => `<tr><td>${bin.start_sec.toFixed(1)}–${bin.end_sec.toFixed(1)}</td>${directions.map(d => `<td>${bin.counts[d]}</td><td>${bin.vehicles_per_min[d].toFixed(1)}</td>`).join('')}</tr>`).join('');
  return `<section class="panel"><h3>${tr("计数线交通统计")}</h3>
    <p>${crossingsText(traffic)}</p>
    <div class="note">${tr("统计基于画面中的车辆框中心。镜头移动、漏检和 ID 切换可能影响结果。每个追踪 ID 每个方向最多计一次。")}</div>
    <div class="table-wrap"><table><thead><tr><th>${tr("视频秒数")}</th><th>${tr("左 → 右")}</th><th>${tr("左 → 右（辆/分）")}</th><th>${tr("右 → 左")}</th><th>${tr("右 → 左（辆/分）")}</th></tr></thead><tbody>${rows}</tbody></table></div>
    <div class="form-actions"><a class="secondary" href="${base}traffic.json?download=1&lang=${language}">${tr("下载交通统计 JSON")}</a><a class="secondary" href="${base}trajectory_points.csv?download=1">${tr("下载轨迹点 CSV")}</a><a class="secondary" href="${base}trajectory_summary.csv?download=1">${tr("下载轨迹时长 CSV")}</a></div>
  </section>`;
}

function uploadTask(e){e.preventDefault();const form=e.target,b=form.querySelector('button[type=submit]');b.disabled=true;$('#language-select').disabled=true;const xhr=new XMLHttpRequest();xhr.open('POST','/api/tasks');$('#upload-bar').hidden=false;xhr.upload.onprogress=e=>{if(e.lengthComputable){const pct=Math.round(e.loaded/e.total*100);$('#upload-bar>div').style.width=pct+'%';$('#upload-status').textContent=pct===100?tr('上传完成，正在检查视频…'):language === 'zh' ? `正在上传 ${pct}%` : `Uploading ${pct}%`}};xhr.onload=()=>{try{const data=JSON.parse(xhr.responseText);if(xhr.status!==201)throw Error(localizeError(data.error)||tr('创建失败'));go('task/'+data.id)}catch(err){toast(err.message);b.disabled=false}};xhr.onerror=()=>{toast(tr('上传失败，请检查本机服务'));b.disabled=false};xhr.onloadend=()=>{$('#language-select').disabled=false};xhr.send(new FormData(form))}
async function switchLanguage(nextLanguage) {
  if (nextLanguage === language) return;
  const page = activePage;
  const fields = [...document.querySelectorAll('#content form [name]')].map(node => ({
    node, name: node.name, type: node.type, value: node.value,
  }));
  const oldVideo = $('#result-video');
  language = nextLanguage;
  try { localStorage.setItem('road-observatory-language', language); } catch {}
  applyLanguage();
  updateBreadcrumb();
  $('#toast').hidden = true;
  try {
    await render();
    if (activePage !== page) return;
    for (const field of fields) {
      const replacement = [...document.querySelectorAll('#content form [name]')]
        .find(node => node.name === field.name);
      if (!replacement) continue;
      if (field.type === 'file') replacement.replaceWith(field.node);
      else replacement.value = field.value;
    }
    const newVideo = $('#result-video');
    if (newVideo && oldVideo) newVideo.replaceWith(oldVideo);
  } catch (error) {
    toast(error.message);
  }
}

$('#language-select').onchange = event => switchLanguage(event.target.value);
applyLanguage();
go(location.hash.slice(1)||'dashboard');
