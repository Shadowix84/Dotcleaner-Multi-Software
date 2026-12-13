#!/usr/bin/env python3
"""
Tests of the desktop app (app/dotcleaner_gui.py + app/i18n.py), run headless.

  * every language has every text, with the same {placeholders} as English
  * the window drives a real clean like a user: choose the drive, Scan, Clean,
    confirm -> junk gone, games kept; Cancel -> nothing deleted
  * safe mode on a Mac-formatted drive, system/home folders refused

Usage: python3 tests/test_app.py        (needs: pip install PySide6-Essentials)
"""
import os
import re
import shutil
import sys
import tempfile
import time

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
os.environ["DOTCLEANER_FS_TYPE"] = "exfat"
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "app"))

from PySide6.QtCore import QSettings                      # noqa: E402
from PySide6.QtWidgets import QApplication                # noqa: E402

import dotcleaner_core as core                            # noqa: E402
import dotcleaner_gui as gui                              # noqa: E402
from i18n import LANGUAGES, NEWS, T                             # noqa: E402

PASS = FAIL = 0


def check(desc, cond):
    global PASS, FAIL
    if cond:
        PASS += 1
        print(f"  ok    {desc}")
    else:
        FAIL += 1
        print(f"  FAIL  {desc}")


def wait_idle(app, w, timeout=30):
    end = time.time() + timeout
    time.sleep(0.05)
    while time.time() < end:
        app.processEvents()
        if not w.busy:
            app.processEvents()
            return True
        time.sleep(0.02)
    return False


def make_card(base):
    card = os.path.join(base, "EASYROMS")
    keep = ["roms/gba/Pokemon Emerald.gba", "roms/gba/Pokemon Emerald.srm", "bios/gba_bios.bin",
            "roms/gba/Game._beta.gba", "roms/.keep", "roms/psx/Thumbs.db"]
    junk = ["roms/gba/._Pokemon Emerald.gba", "roms/gba/.DS_Store", ".Spotlight-V100/Store-V2/db",
            ".Trashes/501/old.gba", ".fseventsd/0001", "__MACOSX/._x", "._.Trashes", ".apdisk"]
    for f in keep + junk:
        p = os.path.join(card, f)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "wb") as fh:
            fh.write(b"x")
    return card, keep, junk


def auto_ok(w, tmp):
    udata = os.path.join(tmp, "undo_auto_data")
    card, _, _ = make_card(os.path.join(tmp, "undo_auto_card"))
    shutil.rmtree(os.path.join(card, ".Trashes"))
    path, kind, out = gui.auto_clean(card, undo_root=udata)
    return kind == "done" and core.latest_backup(udata) is not None and core.restore_backup(udata)[0] == out.deleted


def main():
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="backslashreplace")   # Windows console
    except (AttributeError, ValueError):
        pass
    print("dotcleaner app tests\n")
    app = QApplication.instance() or QApplication(sys.argv)
    tmp = tempfile.mkdtemp(prefix="dotcleaner-apptest.")
    try:
        # --- translations -------------------------------------------------------
        en = T["en"]
        check("5 languages: en, fr, es, zh, hi", list(LANGUAGES) == ["en", "fr", "es", "zh", "hi"])
        for code in LANGUAGES:
            missing = set(en) - set(T[code])
            check(f"{code}: every text translated", not missing)
            bad = [k for k in en if k in T[code] and
                   set(re.findall(r"{(\w+)}", en[k])) != set(re.findall(r"{(\w+)}", T[code][k]))]
            check(f"{code}: same placeholders as English", not bad)
            same = [k for k in en if code != "en" and T[code].get(k) == en[k]
                    and k not in ("step_options", "total", "about")]
            check(f"{code}: texts really translated", len(same) <= 2)

        settings = QSettings(os.path.join(tmp, "settings.ini"), QSettings.IniFormat)
        w = gui.MainWindow(settings)
        w.opt_eject.setChecked(False)
        for code in LANGUAGES:
            w.set_language(code)
            check(f"window switches to {LANGUAGES[code]}", w.scan_btn.text() == T[code]["scan_btn"]
                  and w.t_drive.text() == gui.step_title(T[code]["step_drive"]))
        w.set_language("en")
        check("language is remembered", settings.value("language") == "en")

        # --- scan (preview) -----------------------------------------------------
        card, keep, junk = make_card(tmp)
        w.add_folder(card)
        check("folder selected", w.selected_path() == os.path.realpath(card))
        w.start_scan()
        wait_idle(app, w)
        res = w.last_scan
        check("scan finds the 8 junk items", res is not None and len(res.items) == 8)
        check("scan deletes nothing", all(os.path.lexists(os.path.join(card, j)) for j in junk))
        check("trash warning shown", "Trash holds 1 file" in w.warning.text())
        check("status: preview only", "Preview only" in w.status.text())

        # --- clean, cancelled ---------------------------------------------------
        w._confirm = lambda res: False
        w.start_clean()
        wait_idle(app, w)
        check("cancel: nothing deleted", all(os.path.lexists(os.path.join(card, j)) for j in junk))

        # --- clean, confirmed ---------------------------------------------------
        w._confirm = lambda res: True
        w.start_clean()
        wait_idle(app, w)
        wait_idle(app, w)
        check("clean: junk deleted", not any(os.path.lexists(os.path.join(card, j)) for j in junk))
        check("clean: games, saves, BIOS kept", all(os.path.exists(os.path.join(card, k)) for k in keep))
        check("clean: Windows file kept (option off)", os.path.exists(os.path.join(card, "roms/psx/Thumbs.db")))
        check("status: done", "Done: 8 items deleted" in w.status.text())

        w.opt_windows.setChecked(True)
        w.start_clean()
        wait_idle(app, w)
        check("Windows option: Thumbs.db deleted", not os.path.exists(os.path.join(card, "roms/psx/Thumbs.db")))

        w.start_scan()
        wait_idle(app, w)
        check("second scan: already clean", "Already clean" in w.total.text())

        # --- French messages after a clean --------------------------------------
        w.set_language("fr")
        check("status follows the language", "Déjà propre" in w.status.text() or "Aperçu" in w.status.text()
              or "Déjà propre" in w.total.text())

        # --- safe mode ------------------------------------------------------------
        card2, keep2, junk2 = make_card(os.path.join(tmp, "mac"))
        os.environ["DOTCLEANER_FS_TYPE"] = "apfs"
        w.set_language("en")
        w.add_folder(card2)
        check("safe mode shown for a Mac disk", "safe mode" in w.drive_info.text())
        w.start_clean()
        wait_idle(app, w)
        check("safe mode: ._ and .DS_Store deleted",
              not os.path.exists(os.path.join(card2, "roms/gba/._Pokemon Emerald.gba"))
              and not os.path.exists(os.path.join(card2, "roms/gba/.DS_Store")))
        check("safe mode: system folders kept",
              os.path.exists(os.path.join(card2, ".Spotlight-V100/Store-V2/db"))
              and os.path.exists(os.path.join(card2, ".Trashes/501/old.gba")))
        os.environ["DOTCLEANER_FS_TYPE"] = "exfat"

        # --- refused targets ------------------------------------------------------
        home = os.path.expanduser("~")
        try:
            core.check_target(home)
            refused = False
        except core.TargetError as e:
            refused = e.code == "forbidden"
        check("home folder refused", refused)
        w.add_folder(home)
        w.start_scan()
        wait_idle(app, w)
        check("window shows the refusal", "system or home folder" in w.status.text())
        try:
            core.check_target(os.path.join(tmp, "nope"))
            nf = False
        except core.TargetError as e:
            nf = e.code == "not_found"
        check("missing folder refused", nf)

        # --- clean new drives automatically ----------------------------------------
        from PySide6.QtWidgets import QMessageBox
        base = os.path.join(tmp, "auto")
        old_card, _, _ = make_card(os.path.join(base, "old"))          # plugged in before the option
        new_ok, _, _ = make_card(os.path.join(base, "new_ok"))
        shutil.rmtree(os.path.join(new_ok, ".Trashes"))               # no file in the Trash
        new_trash, _, _ = make_card(os.path.join(base, "new_trash"))  # files in the Trash
        plugged = [old_card]
        real_list = core.list_drives
        core.list_drives = lambda: [core.Drive(p, os.path.basename(p), "exfat", 0, False) for p in plugged]
        real_exec = QMessageBox.exec
        try:
            check("automatic cleaning is off at start", not w.opt_watch.isChecked())
            QMessageBox.exec = lambda self: QMessageBox.No             # the person says no
            w.opt_watch.setChecked(True)
            check("declining the question leaves it off", not w.opt_watch.isChecked())
            QMessageBox.exec = lambda self: QMessageBox.Yes
            w.opt_watch.setChecked(True)
            check("accepting the question turns it on", w.opt_watch.isChecked())
            def spin(n=40):
                for _ in range(n):
                    w._poll_drives()
                    end = time.time() + 0.1
                    while time.time() < end:
                        app.processEvents()
                        time.sleep(0.01)
                wait_idle(app, w)
            spin(6)
            check("a drive already plugged in is left alone",
                  os.path.exists(os.path.join(old_card, "roms/gba/._Pokemon Emerald.gba")))
            plugged.append(new_ok)
            spin(10)
            check("a new drive is cleaned without asking",
                  not os.path.exists(os.path.join(new_ok, "roms/gba/._Pokemon Emerald.gba"))
                  and os.path.exists(os.path.join(new_ok, "roms/gba/Pokemon Emerald.gba")))
            check("the window says so", "EASYROMS" in w.status.text() or "new_ok" in w.status.text() or w.status.isVisible())
            plugged.append(new_trash)
            spin(10)
            check("files in the Trash: nothing is deleted",
                  os.path.exists(os.path.join(new_trash, ".Trashes/501/old.gba"))
                  and os.path.exists(os.path.join(new_trash, "roms/gba/._Pokemon Emerald.gba")))
            lines = w.history_lines()
            check("history lists the automatic cleaning (once)", sum("[automatic]" in l for l in lines) == 1)
            check("history lists the cleanings done by hand", any("[" not in l and "/" not in l[:4] and l[:2] == "20" for l in lines))
            check("history starts with the total of everything cleaned", lines[0].startswith("Total:") and lines[1] == "")
            w.opt_watch.setChecked(False)
            # --- keyboard, names for screen readers, what's new ------------------------------
            from PySide6.QtGui import QShortcut
            keys = {sc.key().toString() for sc in w.findChildren(QShortcut)}
            check("keyboard shortcuts exist (scan, clean, history, refresh)",
                  {"Ctrl+Return", "Ctrl+Shift+Return", "Ctrl+Shift+H", "F5"} <= keys)
            check("buttons show their shortcut in the tooltip", w.scan_btn.toolTip() != "" and w.history_btn.toolTip() != "")
            check("main controls have an accessible name",
                  all(x.accessibleName() for x in (w.drive_combo, w.lang_combo, w.item_list, w.progress)))
            w.settings.setValue("seen_version", "")
            check("what's new: nothing on the very first start", w.maybe_show_news(modal=False) is None
                  and w.settings.value("seen_version") == gui.core.VERSION)
            w.settings.setValue("seen_version", "0.0.1")
            gui.NEWS[gui.core.VERSION] = {"en": ["test line"]}
            check("what's new: shown once after an update", w.maybe_show_news(modal=False) == "•  test line"
                  and w.maybe_show_news(modal=False) is None)
            gui.NEWS.pop(gui.core.VERSION, None)
            # --- files to delete shown by folder ----------------------------------------
            w.last_scan = core.scan(core.check_target(old_card))
            w._fill_list()
            tops = [w.item_list.topLevelItem(i) for i in range(w.item_list.topLevelItemCount())]
            check("list is grouped by folder", len(tops) >= 2 and all(t.childCount() >= 1 for t in tops))
            check("grouped list has every item", sum(t.childCount() for t in tops) == len(w.last_scan.items))
            # --- report of the last cleaning --------------------------------------------
            check("a report of the last cleaning was saved", os.path.exists(w.report_path()))
            rep_text = open(w.report_path(), encoding="utf-8").read()
            check("report: header, counts and the deleted files",
                  "Dotcleaner " in rep_text and "Deleted:" in rep_text and "(automatic)" in rep_text
                  and "._Pokemon Emerald.gba" in rep_text and "bios/gba_bios.bin" not in rep_text)
            dest = os.path.join(tmp, "my-report.txt")
            check("report can be exported", w.export_report(dest) and open(dest, encoding="utf-8").read() == rep_text)
            # --- drag and drop of a folder ----------------------------------------------
            from PySide6.QtCore import QMimeData, QUrl
            drop_dir = os.path.join(tmp, "dropped folder"); os.makedirs(drop_dir)
            class Ev:
                def __init__(self, md): self._md = md; self.ok = False
                def mimeData(self): return self._md
                def acceptProposedAction(self): self.ok = True
            md = QMimeData(); md.setUrls([QUrl.fromLocalFile(drop_dir)])
            ev = Ev(md); w.dropEvent(ev)
            check("dropping a folder selects it", ev.ok and w.selected_path() == os.path.realpath(drop_dir))
            md2 = QMimeData(); md2.setUrls([QUrl.fromLocalFile(os.path.join(drop_dir, "file.txt"))])
            ev2 = Ev(md2); w.dropEvent(ev2)
            check("dropping a file (not a folder) does nothing", not ev2.ok)
            # --- reminder after a big copy ----------------------------------------------
            st = {}; M = 1024 * 1024
            seq = [100 * M, 100 * M, 160 * M, 230 * M, 230 * M, 230 * M, 230 * M]
            res_ = [gui.remind_step(st, u) for u in seq]
            check("reminder fires once, after the copy stops", res_ == [False, False, False, False, False, True, False])
            st2 = {}
            small = [gui.remind_step(st2, u) for u in (100 * M, 101 * M, 101 * M, 101 * M, 101 * M)]
            check("a small write does not remind", not any(small))
            # --- undo of the last cleaning -----------------------------------------------
            ucard, _, _ = make_card(os.path.join(tmp, "undo_card"))
            udata = os.path.join(tmp, "undo_data")
            def junk_names(c):
                return sorted(os.path.relpath(os.path.join(d, n), c) for d, ds, fs in os.walk(c) for n in ds + fs
                              if n.startswith("._") or n in (".DS_Store", ".Spotlight-V100", ".Trashes"))
            before = junk_names(ucard)
            sc = core.scan(core.check_target(ucard))
            check("undo: a copy is made before deleting", core.backup_items(sc, udata, drive="UCARD") is not None)
            core.clean(sc)
            check("undo: the junk is gone after cleaning", junk_names(ucard) == [])
            r = core.restore_backup(udata)
            check("undo: everything comes back", r is not None and r[0] == len(sc.items) and junk_names(ucard) == before)
            check("undo: games and BIOS were never touched", os.path.exists(os.path.join(ucard, "roms/gba/Pokemon Emerald.gba")))
            check("undo: only once (the copy is used up)", core.restore_backup(udata) is None)
            sc = core.scan(core.check_target(ucard))
            check("undo: too big -> no copy, cleaning goes on", core.backup_items(sc, udata, limit=-1) is None)
            core.backup_items(sc, udata); core.clean(sc)
            os.makedirs(os.path.join(ucard, "roms/gba"), exist_ok=True)
            open(os.path.join(ucard, "roms/gba/._Pokemon Emerald.gba"), "w").write("new")
            r = core.restore_backup(udata)
            check("undo: a file that exists again is not overwritten",
                  r is not None and r[1] >= 1 and open(os.path.join(ucard, "roms/gba/._Pokemon Emerald.gba")).read() == "new")
            core.backup_items(core.scan(core.check_target(ucard)), udata)
            man = [os.path.join(udata, "undo", d, "manifest.json") for d in os.listdir(os.path.join(udata, "undo"))][0]
            os.utime(man, (0, 0))
            check("undo: a copy older than 7 days is removed", core.latest_backup(udata) is None)
            check("undo: auto cleaning keeps a copy too",
                  auto_ok(w, tmp))
        finally:
            core.list_drives = real_list
            QMessageBox.exec = real_exec
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    # --- colours: readable text (WCAG AA, 4.5:1) in the light and the dark theme ----------
    def lum(h):
        h = h.lstrip("#")
        r, g, b = [int(h[k:k + 2], 16) / 255 for k in (0, 2, 4)]
        f = lambda c: c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
        return 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(b)

    def ratio(a, b):
        hi, lo = sorted((lum(a), lum(b)), reverse=True)
        return (hi + 0.05) / (lo + 0.05)

    for name, c in (("light", gui.LIGHT), ("dark", gui.DARK)):
        pairs = [("text", "bg"), ("text", "card"), ("muted", "card"), ("muted", "bg"), ("accent", "card"),
                 ("ok", "okbg"), ("err", "errbg"), ("warn", "warnbg"), ("muted", "soft")]
        worst = min((ratio(c[a], c[b]), a, b) for a, b in pairs)
        check(f"contrast {name}: every text colour is readable (worst {worst[1]}/{worst[2]} {worst[0]:.2f})", worst[0] >= 4.5)
        check(f"contrast {name}: white on the buttons and badges",
              min(ratio("#ffffff", c["btn1"]), ratio("#ffffff", c["btn2"])) >= 4.5)
    check("what's new exists in the 5 languages for every version",
          all(set(v) == set(LANGUAGES) and all(v.values()) for v in NEWS.values()))

    print(f"\n{PASS} passed, {FAIL} failed")
    return 1 if FAIL else 0


if __name__ == "__main__":
    sys.exit(main())
