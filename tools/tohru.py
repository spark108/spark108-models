"""Export both Tohru poses from their editable Blender scenes."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from export_blend import export_scene

export_scene('tohru', 1.80)
export_scene('tohru_smile', 1.80)
