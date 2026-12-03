"""Localize human-readable report values at download time."""
from copy import deepcopy


MESSAGES = {
    "en": {
        "model.yolo11s": "YOLO11s · Pretrained",
        "summary.track_ids": "Unique track IDs are not an exact vehicle count. Occlusion, camera motion, and track breaks can cause double counting. Result videos are silent.",
        "traffic.image_space": "Counts are based on image-space crossings. Camera motion, missed detections, and ID switches can affect the counts. No camera registration or physical speed estimates are applied.",
    },
    "zh": {
        "model.yolo11s": "YOLO11s · 预训练",
        "summary.track_ids": "累计追踪 ID 并非真实独立车辆数，遮挡、无人机移动和跟踪中断可能造成重复计数。结果视频不含音频。",
        "traffic.image_space": "统计基于画面中的过线事件。镜头移动、漏检和 ID 切换可能影响计数。未做相机配准或实际车速估算。",
    },
}


def render_report(report, filename, language):
    catalog = MESSAGES.get(language, MESSAGES["en"])
    result = deepcopy(report)
    if filename == "summary.json":
        result["note"] = catalog.get(result.get("note_key", "summary.track_ids"), result.get("note"))
        model_key = result.get("model_label_key")
        if model_key is None and result.get("model") == "YOLO11s · 预训练":
            model_key = "model.yolo11s"
        result["model"] = catalog.get(model_key, result.get("model"))
        traffic = result.get("traffic")
    else:
        traffic = result
    if traffic is not None:
        traffic["limitation"] = catalog.get(
            traffic.get("limitation_key", "traffic.image_space"), traffic.get("limitation"))
    return result
