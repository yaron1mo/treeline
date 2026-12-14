"""Join captured PNG frames into one GIF.

Usage: python tools/art/frames_to_gif.py <frames_dir> <out.gif> [fps] [max_width]
Used for the Unity direction catalog (AgentTools.CaptureCatalog).
"""
import glob
import os
import sys

from PIL import Image


def main():
    src, out = sys.argv[1], sys.argv[2]
    fps = int(sys.argv[3]) if len(sys.argv) > 3 else 12
    max_w = int(sys.argv[4]) if len(sys.argv) > 4 else 720
    files = sorted(glob.glob(os.path.join(src, "*.png")))
    if not files:
        raise SystemExit("no frames in " + src)
    frames = []
    for f in files:
        im = Image.open(f).convert("RGB")
        if im.width > max_w:
            im = im.resize((max_w, im.height * max_w // im.width), Image.NEAREST)
        frames.append(im)
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    frames[0].save(out, save_all=True, append_images=frames[1:], duration=1000 // fps, loop=0, optimize=True)
    print(out, len(frames), "frames", frames[0].size)


if __name__ == "__main__":
    main()
