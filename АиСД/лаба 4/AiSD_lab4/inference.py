#!/usr/bin/env python3
"""Run inference with a fine-tuned YOLOv8s orange traffic-cone detector."""

import argparse
from pathlib import Path

from ultralytics import YOLO


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="YOLOv8s inference for orange traffic-cone detection.")
    parser.add_argument("--weights", default="runs/detect/yolov8s_orange_cone-2/weights/best.pt", help="fine-tuned best.pt path")
    parser.add_argument("--source", default="datasets/orange_cones/test/images", help="image, directory, or video")
    parser.add_argument("--conf", type=float, default=0.4, help="confidence threshold")
    parser.add_argument("--imgsz", type=int, default=640, help="input image size")
    parser.add_argument("--device", default="cpu", help="device: cpu or GPU index, for example 0")
    parser.add_argument("--name", default="orange_cone_test", help="output directory name")
    return parser.parse_args()


def saved_visualizations_path(results: list, fallback: Path) -> Path:
    """Return Ultralytics' actual output directory when inference produced results."""
    return Path(results[0].save_dir) if results else fallback


def main() -> None:
    args = parse_args()
    model = YOLO(args.weights)
    results = model.predict(
        source=args.source,
        conf=args.conf,
        imgsz=args.imgsz,
        device=args.device,
        save=True,
        project="runs/predict",
        name=args.name,
        line_width=2,
    )

    total = 0
    print("\n" + "=" * 60)
    print("DETECTION RESULTS:")
    for result in results:
        image_name = Path(result.path).name
        detected = len(result.boxes)
        total += detected
        print(f"  {image_name}: {detected} object(s)")
        for box in result.boxes:
            class_name = model.names[int(box.cls)]
            confidence = float(box.conf)
            print(f"      {class_name}: confidence {confidence:.2f}")
    print("=" * 60)
    print(f"Total detections: {total}")
    output_dir = saved_visualizations_path(results, Path("runs/predict") / args.name)
    print(f"Saved visualizations: {output_dir}")


if __name__ == "__main__":
    main()
