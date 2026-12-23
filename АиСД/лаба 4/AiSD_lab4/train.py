#!/usr/bin/env python3
"""Fine-tune COCO-pretrained YOLOv8s for orange traffic-cone detection."""

import argparse
from pathlib import Path

from ultralytics import YOLO


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Fine-tune YOLOv8s for orange traffic-cone detection.")
    parser.add_argument("--model", default="yolov8s.pt", help="COCO-pretrained YOLOv8s weights")
    parser.add_argument("--data", default="data.yaml", help="dataset configuration path")
    parser.add_argument("--epochs", type=int, default=50, help="training epochs")
    parser.add_argument("--imgsz", type=int, default=640, help="input image size")
    parser.add_argument("--batch", type=int, default=8, help="batch size")
    parser.add_argument("--device", default="cpu", help="device: cpu or GPU index, for example 0")
    parser.add_argument("--name", default="yolov8s_orange_cone", help="experiment directory name")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    model = YOLO(args.model)
    model.train(
        data=args.data,
        epochs=args.epochs,
        imgsz=args.imgsz,
        batch=args.batch,
        device=args.device,
        name=args.name,
        patience=15,
        hsv_h=0.015,
        hsv_s=0.7,
        hsv_v=0.4,
        degrees=5.0,
        translate=0.1,
        scale=0.5,
        fliplr=0.5,
        mosaic=1.0,
    )

    best_weights = Path(model.trainer.save_dir) / "weights" / "best.pt"
    metrics = YOLO(best_weights).val(data=args.data, imgsz=args.imgsz, batch=args.batch, device=args.device)
    print("\n" + "=" * 52)
    print("VALIDATION METRICS:")
    print(f"  mAP@50    : {metrics.box.map50:.4f}")
    print(f"  mAP@50-95 : {metrics.box.map:.4f}")
    print(f"  Precision : {metrics.box.mp:.4f}")
    print(f"  Recall    : {metrics.box.mr:.4f}")
    print("=" * 52)
    print(f"Best weights: {best_weights}")


if __name__ == "__main__":
    main()
