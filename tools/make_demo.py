#!/usr/bin/env python3
"""Short demo of the real app (about 10 s): choose a card, scan, clean, done.

    QT_QPA_PLATFORM=offscreen python3 tools/make_demo.py [OUT_DIR]

Frames come from the app itself (offscreen), then ffmpeg builds docs/demo-app.mp4 and docs/demo-app.gif.
"""
import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "app"))
os.environ.setdefault("DOTCLEANER_FS_TYPE", "exfat")

import dotcleaner_core as core                      # noqa: E402
import dotcleaner_gui as gui                        # noqa: E402
from PySide6.QtCore import QSettings                # noqa: E402

FPS = 10


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "docs")
    work = tempfile.mkdtemp(prefix="dotcleaner-demo.")
    frames = os.path.join(work, "f")
    os.makedirs(frames)
    app = gui.make_app(sys.argv)
    w = gui.MainWindow(QSettings(os.path.join(work, "s.ini"), QSettings.IniFormat))
    card = gui._make_demo_card(work)
    w.add_folder(card)
    w.drive_combo.setItemText(w.drive_combo.findData(os.path.realpath(card)), "💾  EASYROMS   —   exfat, 29.7 GB")
    w.set_language("en")
    w.show()
    n = [0]

    def grab(seconds):
        w.drive_info.setText("/Volumes/EASYROMS")
        gui.set_kind(w.drive_info, "path")
        for _ in range(3):
            app.processEvents()
        content = w._scroll.widget()                           # full height, whatever the screen size
        w._scroll.setWidgetResizable(False)
        for _ in range(2):
            content.resize(720, content.heightForWidth(720) if content.hasHeightForWidth()
                           else content.sizeHint().height())
            app.processEvents()
        img = content.grab()
        for _ in range(max(1, int(seconds * FPS))):
            img.save(os.path.join(frames, "%04d.png" % n[0]))
            n[0] += 1

    scan = core.scan(core.check_target(card), windows=False)
    grab(1.5)                                                   # 1. the card is chosen
    w.last_scan = scan                                          # 2. scan result
    w._render_scan()
    w._show_status("preview_only")
    grab(3.0)
    total = len(scan.items)                                     # 3. cleaning, with its progress bar
    w._set_busy(True, "cleaning")
    for i in range(0, 21):
        w._on_progress(round(total * i / 20), total)
        grab(0.1)
    w._set_busy(False)
    w._clear_results()                                          # 4. done
    w.ready.hide()
    w._show_status("done", {"items": total, "size": scan.total_size})
    w._show_status("ejected", {"drive": "EASYROMS"}, append=True)
    grab(3.5)

    mp4 = os.path.join(out, "demo-app.mp4")
    gif = os.path.join(out, "demo-app.gif")
    scale = "scale=480:-2:flags=lanczos"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", os.path.join(frames, "%04d.png"),
                    "-vf", scale + ",format=yuv420p", "-c:v", "libx264", "-crf", "24", "-preset", "veryfast",
                    "-movflags", "+faststart", mp4 + ".tmp.mp4"], check=True)
    os.replace(mp4 + ".tmp.mp4", mp4)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", os.path.join(frames, "%04d.png"),
                    "-vf", scale + ",split[a][b];[a]palettegen=max_colors=64[p];[b][p]paletteuse=dither=none",
                    "-fps_mode", "cfr", "-r", str(FPS), "-loop", "0", gif + ".tmp.gif"], check=True)
    os.replace(gif + ".tmp.gif", gif)
    shutil.rmtree(work, ignore_errors=True)
    print("saved", mp4, gif)


if __name__ == "__main__":
    main()
