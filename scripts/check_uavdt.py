"""Inspect UAVDT data and produce reproducible annotation evidence (no model)."""
import argparse
import csv
import json
from collections import Counter, defaultdict
from pathlib import Path
from PIL import Image, ImageDraw


def read_rows(path):
    with path.open(encoding="utf-8-sig") as handle:
        return [[int(float(v)) for v in row] for row in csv.reader(handle) if row]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--data-root", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    image_root = args.data_root / "UAV-benchmark-M"
    gt_root = args.data_root / "UAV-benchmark-MOTD_v1.0" / "GT"
    records = []
    for attr in sorted((args.data_root / "M_attr").glob("*/*_attr.txt")):
        name = attr.stem.replace("_attr", "").strip()
        flags = read_rows(attr)[0]
        frames = sorted((image_root / name).glob("img*.jpg"))
        mot = read_rows(gt_root / (name + "_gt.txt"))
        whole = read_rows(gt_root / (name + "_gt_whole.txt"))
        if len(flags) != 10 or any(len(row) != 9 for row in mot + whole):
            raise ValueError("Unexpected annotation format: " + name)
        frame_ids = {int(frame.stem[3:]) for frame in frames}
        missing = sorted({row[0] for row in mot + whole} - frame_ids)
        if missing:
            raise ValueError(f"{name}: missing annotated frames {missing[:10]}")
        if any(row[4] <= 0 or row[5] <= 0 for row in mot + whole):
            raise ValueError("Nonpositive box size: " + name)
        tracks = defaultdict(set)
        for row in mot:
            if row[6] == 1:
                tracks[row[1]].add(row[0])
        gaps = []
        for identity, observed in tracks.items():
            ordered = sorted(observed)
            for before, after in zip(ordered, ordered[1:]):
                if after > before + 1:
                    gaps.append({"id": identity, "before": before, "after": after,
                                 "missing_frames": after - before - 1})
        records.append({"sequence": name, "split": attr.parent.name,
                        "frames": len(frames), "identities": len(tracks),
                        "low_altitude": bool(flags[3]), "attributes": flags,
                        "occlusion_counts": dict(Counter(str(row[7]) for row in whole)),
                        "annotation_gap_candidates": gaps})
    low_train = [r for r in records if r["low_altitude"] and r["split"] == "train"]
    if not low_train:
        raise ValueError("No low-altitude training sequence available")
    chosen = max(low_train, key=lambda r: sum(int(k != "1") * v for k, v in r["occlusion_counts"].items()))
    name = chosen["sequence"]
    rows = read_rows(gt_root / (name + "_gt_whole.txt"))
    occupied = Counter(row[0] for row in rows if row[7] in (2, 3, 4))
    center = occupied.most_common(1)[0][0] if occupied else 1
    selected = sorted({max(1, center - 15), center, min(chosen["frames"], center + 15)})
    tiles = []
    for frame in selected:
        with Image.open(image_root / name / f"img{frame:06d}.jpg") as source:
            im = source.convert("RGB")
        draw = ImageDraw.Draw(im)
        for row in rows:
            if row[0] != frame:
                continue
            _, identity, x, y, width, height, _, occ, category = row
            color = "yellow" if occ != 1 else "lime"
            draw.rectangle((x, y, x + width, y + height), outline=color, width=2)
            draw.text((x, max(0, y - 12)), f"ID {identity} occ {occ}", fill=color,
                      stroke_width=1, stroke_fill="black")
        im.thumbnail((900, 480))
        tile = Image.new("RGB", (900, 510), "#17202a")
        tile.paste(im, (0, 30))
        ImageDraw.Draw(tile).text((12, 8), f"Ground truth | {name} | frame {frame}", fill="white")
        tiles.append(tile)
    sheet = Image.new("RGB", (900, 510 * len(tiles)), "#17202a")
    for index, tile in enumerate(tiles):
        sheet.paste(tile, (0, 510 * index))
    sheet.save(args.out / "annotation_preview.jpg")
    summary = {"sequences": len(records), "frames": sum(r["frames"] for r in records),
               "low_altitude_sequences": sum(r["low_altitude"] for r in records),
               "low_altitude_train_sequences": len(low_train), "preview_sequence": name,
               "preview_frames": selected, "records": records,
               "caution": "Annotation gaps are candidates, not confirmed natural occlusions. Preview shows ground truth, not predictions."}
    (args.out / "data_check.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps({k: v for k, v in summary.items() if k != "records"}, indent=2))


if __name__ == "__main__":
    main()
