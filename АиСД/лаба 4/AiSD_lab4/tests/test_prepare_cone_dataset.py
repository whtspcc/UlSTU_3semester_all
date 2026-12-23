from pathlib import Path
import tempfile
import unittest

from prepare_cone_dataset import create_orange_cone_subset


def write_image_and_label(root: Path, split: str, name: str, label_lines: str) -> None:
    image_dir = root / split / "images"
    label_dir = root / split / "labels"
    image_dir.mkdir(parents=True, exist_ok=True)
    label_dir.mkdir(parents=True, exist_ok=True)
    (image_dir / f"{name}.jpg").write_bytes(b"test-image")
    (label_dir / f"{name}.txt").write_text(label_lines, encoding="utf-8")


class CreateOrangeConeSubsetTests(unittest.TestCase):
    def test_creates_one_class_subset_and_remaps_orange_labels(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            root = Path(temporary_directory)
            source = root / "source"
            destination = root / "orange_cones"
            write_image_and_label(source, "train", "orange", "4 0.5 0.5 0.2 0.2\n7 0.1 0.1 0.1 0.1\n")
            write_image_and_label(source, "train", "not_orange", "7 0.5 0.5 0.2 0.2\n")
            write_image_and_label(source, "valid", "large_orange", "2 0.4 0.4 0.3 0.3\n")
            write_image_and_label(source, "test", "orange_plain", "3 0.3 0.3 0.2 0.2\n")

            summary = create_orange_cone_subset(
                source_root=source,
                destination_root=destination,
                split_limits={"train": 1, "valid": 1, "test": 1},
                seed=7,
            )

            self.assertEqual(summary, {"train": 1, "valid": 1, "test": 1})
            self.assertTrue((destination / "train" / "images" / "orange.jpg").exists())
            self.assertFalse((destination / "train" / "images" / "not_orange.jpg").exists())
            self.assertEqual(
                (destination / "train" / "labels" / "orange.txt").read_text(encoding="utf-8"),
                "0 0.5 0.5 0.2 0.2\n",
            )
            self.assertEqual(
                (destination / "valid" / "labels" / "large_orange.txt").read_text(encoding="utf-8"),
                "0 0.4 0.4 0.3 0.3\n",
            )
            self.assertEqual(
                (destination / "test" / "labels" / "orange_plain.txt").read_text(encoding="utf-8"),
                "0 0.3 0.3 0.2 0.2\n",
            )


if __name__ == "__main__":
    unittest.main()
