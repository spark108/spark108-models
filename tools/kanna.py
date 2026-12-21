"""Export Kanna from the editable Blender scene."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from export_blend import export_scene

export_scene('kanna', 1.44)
