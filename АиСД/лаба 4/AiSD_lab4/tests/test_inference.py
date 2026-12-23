from pathlib import Path
from types import SimpleNamespace
import unittest

from inference import saved_visualizations_path


class SavedVisualizationsPathTests(unittest.TestCase):
    def test_uses_actual_ultralytics_save_directory(self) -> None:
        result = SimpleNamespace(save_dir=Path("runs/detect/runs/predict/orange_cone_test"))

        self.assertEqual(
            saved_visualizations_path([result], Path("runs/predict/orange_cone_test")),
            Path("runs/detect/runs/predict/orange_cone_test"),
        )

    def test_uses_configured_path_when_there_are_no_results(self) -> None:
        fallback = Path("runs/predict/orange_cone_test")

        self.assertEqual(saved_visualizations_path([], fallback), fallback)


if __name__ == "__main__":
    unittest.main()
