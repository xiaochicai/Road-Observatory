Early frames 1/15/25 plus frames72/114 of the same GT vehicle4. Both show the same crop at the same scale.
Earlier views show the original output ID11, matched to the same GT4; light occlusion exists already. Frame72: cached YOLO boxes (confidence >=0.10) have zero IoU with this target GT box. Arrow uses GT only to identify the partially hidden vehicle.
Frame114: green is the actual cached YOLO detection, red is the OLD LOST TRACK prediction before association, NOT a drifting YOLO detection. The vehicle is matched to new output ID351. Configuration is OC-SORT, use_byte=False, buffer90.
The 42-frame separation is approximately 1.4 seconds at 30FPS. This is a before/after evidence pair, not a full trace of how the prediction evolved.
