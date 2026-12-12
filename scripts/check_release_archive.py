"""Check scanner exclusion and GDExtension paths in a finished release ZIP."""
from pathlib import PurePosixPath
import re
import sys
import zipfile


def check(archive):
    with zipfile.ZipFile(archive) as package:
        files = {item.filename for item in package.infolist() if not item.is_dir()}
        manifests = [name for name in files if name.endswith(".gdextension")]
        if len(manifests) != 1:
            raise ValueError(f"{archive}: expected one GDExtension, found {manifests}")
        manifest = manifests[0]
        root = manifest.removesuffix("addons/godot_servo/godot_servo.gdextension")
        if root == manifest:
            raise ValueError(f"{archive}: unexpected manifest path {manifest}")
        if any(PurePosixPath(name).name.lower() == "gst-plugin-scanner.exe" for name in files):
            raise ValueError(f"{archive}: contains gst-plugin-scanner.exe")
        paths = re.findall(r'"res://([^"]+)"', package.read(manifest).decode())
        missing = [path for path in paths if root + path not in files]
        if not paths or missing:
            raise ValueError(f"{archive}: invalid GDExtension paths: {missing}")
        print(f"{archive}: checked {len(paths)} resource paths")


if __name__ == "__main__":
    for archive in sys.argv[1:]:
        check(archive)
