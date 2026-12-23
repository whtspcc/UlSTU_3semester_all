#!/usr/bin/env python3
"""Create a 150-image, one-class YOLO dataset for orange traffic-cone detection.

The source dataset is expected to use these Cone Detection class IDs:
2 (large_orange_cone), 3 (orange), and 4 (orange_cone).  The output keeps
only these annotations and remaps all of them to class 0 (traffic_cone).
"""

import argparse
import random
import shutil
from pathlib import Path

ORANGE_CLASS_IDS = {2, 3, 4}
DEFAULT_LIMITS = {"train": 120, "valid": 15, "test": 15}


def orange_labels(label_path: Path) -> list[str]:
    """Return YOLO labels for orange cones, remapped to the sole class ID."""
    labels = []
    for line in label_path.read_text(encoding="utf-8").splitlines():
        fields = line.split()
        if fields and int(fields[0]) in ORANGE_CLASS_IDS:
            labels.append(" ".join(["0", *fields[1:]]))
    return labels


def create_orange_cone_subset(
    source_root: Path,
    destination_root: Path,
    split_limits: dict[str, int] = DEFAULT_LIMITS,
    seed: int = 42,
) -> dict[str, int]:
    """Copy a deterministic single-class subset without modifying the source."""
    if destination_root.exists():
        raise FileExistsError(
            f"Destination already exists: {destination_root}. Choose another path or remove it first."
        )

    rng = random.Random(seed)
    summary = {}
    for split, limit in split_limits.items():
        image_dir = source_root / split / "images"
        label_dir = source_root / split / "labels"
        candidates = []
        for image_path in sorted(image_dir.iterdir()):
            if not image_path.is_file():
                continue
            label_path = label_dir / f"{image_path.stem}.txt"
            if label_path.exists() and orange_labels(label_path):
                candidates.append((image_path, label_path))

        if len(candidates) < limit:
            raise ValueError(f"{split}: need {limit} orange-cone images, found {len(candidates)}")

        selected = rng.sample(candidates, limit)
        destination_images = destination_root / split / "images"
        destination_labels = destination_root / split / "labels"
        destination_images.mkdir(parents=True, exist_ok=True)
        destination_labels.mkdir(parents=True, exist_ok=True)

        for image_path, label_path in selected:
            shutil.copy2(image_path, destination_images / image_path.name)
            labels = orange_labels(label_path)
            (destination_labels / f"{image_path.stem}.txt").write_text(
                "\n".join(labels) + "\n", encoding="utf-8"
            )
        summary[split] = len(selected)
    return summary


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Prepare a one-class orange-cone YOLO dataset.")
    parser.add_argument("--source", type=Path, default=Path("datasets/cones"))
    parser.add_argument("--destination", type=Path, default=Path("datasets/orange_cones"))
    parser.add_argument("--seed", type=int, default=42)
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    summary = create_orange_cone_subset(args.source, args.destination, seed=args.seed)
    total = sum(summary.values())
    print(f"Created {total} images in {args.destination}.")
    for split, count in summary.items():
        print(f"  {split}: {count}")


if __name__ == "__main__":
    main()
