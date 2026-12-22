#!/usr/bin/env python3
"""Print a Rotato device's exact screen resolution, so screenshots can be
captured at that size before making mockups.

    python3 scripts/device_info.py "MacBook Pro M3 14-inch"
    python3 scripts/device_info.py "iPhone 17 Pro Max" --json

Rotato downloads the device the first time (needs network, can take a while).
The CLI has no "list devices" command: see SKILL.md for how to find names.
"""
import argparse
import json
import os
import struct
import subprocess
import sys
import tempfile
import zlib

HERE = os.path.dirname(os.path.abspath(__file__))
ROTATO = os.path.join(HERE, "rotato.sh")


def placeholder_png(path):
    """A small grey PNG; Rotato fits any image to the screen."""
    def chunk(kind, data):
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
    raw = b"".join(b"\x00" + b"\x80\x80\x80" * 64 for _ in range(64))
    with open(path, "wb") as f:
        f.write(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", 64, 64, 8, 2, 0, 0, 0))
                + chunk(b"IDAT", zlib.compress(raw)) + chunk(b"IEND", b""))


def probe(device):
    with tempfile.TemporaryDirectory() as work:
        image = os.path.join(work, "probe.png")
        project = os.path.join(work, "probe.rotato")
        placeholder_png(image)
        created = subprocess.run([ROTATO, "create", project, "--device", device, "--screen-media", image,
                                  "--timeout", "900"], capture_output=True, text=True)
        if created.returncode != 0:
            sys.exit(f"Rotato couldn't create {device!r}:\n{created.stdout}{created.stderr}\n"
                     "Check the exact device name (see SKILL.md, 'Device names').")
        out = subprocess.run([ROTATO, "inspect", project, "--json"], capture_output=True, text=True, check=True)
        return json.loads(out.stdout)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("device", help='exact Rotato device name, e.g. "MacBook Pro M3 14-inch"')
    parser.add_argument("--json", action="store_true", help="print machine-readable JSON")
    args = parser.parse_args()

    info = probe(args.device)
    devices = []
    for dev in info.get("devices", []):
        screen = dev.get("screen") or {}
        w, h = screen.get("width"), screen.get("height")
        devices.append({
            "name": args.device,
            "model": dev.get("model") or dev.get("name"),
            "screen_px": [w, h],
            "viewport_2x": [w // 2, h // 2] if w and h else None,
            "viewport_3x": [round(w / 3), round(h / 3)] if w and h else None,
            "extra_displays": len(dev.get("displays") or []),
            "default_animations": sorted({a.get("track") for a in info.get("animations", [])}),
        })
    if args.json:
        print(json.dumps(devices, indent=2))
        return
    for d in devices:
        w, h = d["screen_px"]
        print(f"device:     {d['name']}  (model {d['model']})")
        print(f"screen:     {w} x {h} px  <- capture screenshots at exactly this size")
        if d["viewport_2x"]:
            print(f"browser:    {d['viewport_2x'][0]} x {d['viewport_2x'][1]} CSS px at deviceScaleFactor 2"
                  f"  (or {d['viewport_3x'][0]} x {d['viewport_3x'][1]} at 3)")
        if d["extra_displays"]:
            print(f"displays:   {d['extra_displays']} extra (use --screen-id; see inspect --json)")
        if d["default_animations"]:
            print(f"animations: the default scene has {', '.join(d['default_animations'])} "
                  "(mockup.py removes them for stills)")


if __name__ == "__main__":
    main()
