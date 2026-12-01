"""Apply the temporary focus-event fix to the pinned Servo Git checkout."""
import json
from pathlib import Path
import subprocess

REV = "d2dbe8ba566e2544c26ce2a79a3e525b85df94e4"
metadata = json.loads(subprocess.check_output(
    ["cargo", "metadata", "--format-version", "1", "--locked"], text=True, encoding="utf-8"
))
package = next(p for p in metadata["packages"] if p["name"] == "servo-script")
if package["version"] != "0.9.0" or REV not in (package["source"] or ""):
    raise SystemExit("Review/remove the Servo select fix before changing the pinned revision")
path = Path(package["manifest_path"]).parent / "dom/html/form_controls/htmlselectelement.rs"
source = path.read_text(encoding="utf-8")
before = '*event.upcast::<Event>().type_() != *"blur"'
after = '*event.upcast::<Event>().type_() == *"blur"'
changed = source.count(before) == 1
if changed:
    path.write_text(source.replace(before, after), encoding="utf-8")
    print("Patched Servo select dismissal to handle blur instead of focus")
elif source.count(after) != 1:
    raise SystemExit("Unexpected Servo select source; refusing to patch")


# Cargo treats Git sources as immutable, so invalidate any unpatched artifacts.
marker = Path(metadata["target_directory"]) / ("servo-select-fixed-" + REV)
if changed or not marker.exists():
    subprocess.run(["cargo", "clean", "-p", "servo-script"], check=True)
    marker.parent.mkdir(parents=True, exist_ok=True)
    marker.touch()
