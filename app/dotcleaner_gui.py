#!/usr/bin/env python3
"""
Dotcleaner — desktop app (macOS .dmg, Windows .exe, Linux).

Same steps as the shell version:  1. Choose a drive · 2. Options · 3. Scan · 4. Clean · Help · Quit
plus a language menu: English, Français, Español, 中文, हिन्दी.

Run from source:  pip install PySide6-Essentials && python3 app/dotcleaner_gui.py
Self-test:        python3 app/dotcleaner_gui.py --selftest
Screenshots:      python3 app/dotcleaner_gui.py --screenshots DIR
Dark theme:       DOTCLEANER_THEME=dark (otherwise it follows the system)
"""
import json
import os
import shutil
import re
import sys
import tempfile
import threading
import time

from PySide6.QtCore import QObject, QSettings, QLocale, QStandardPaths, QTimer, QUrl, Qt, Signal
from PySide6.QtGui import QColor, QDesktopServices, QIcon, QKeySequence, QPalette, QPixmap, QShortcut
from PySide6.QtWidgets import (QApplication, QCheckBox, QComboBox, QFileDialog, QFrame,
                               QHBoxLayout, QLabel, QMessageBox, QProgressBar,
                               QPushButton, QScrollArea, QSizePolicy, QSystemTrayIcon,
                               QTreeWidget, QTreeWidgetItem, QVBoxLayout, QWidget)

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dotcleaner_core as core                                          # noqa: E402
from i18n import LANGUAGES, NEWS, T, UNITS, items as items_text, tr          # noqa: E402

REPO_URL = "https://github.com/Shadowix84/Dotcleaner-Multi-Software"
SITE_URL = "https://shadowix84.github.io/Dotcleaner-Multi-Software/"
CATEGORIES = ("appledouble", "ds_store", "system", "windows")

LIGHT = dict(bg="#f2f5fb", card="#ffffff", line="#e1e7f1", text="#15203a", muted="#5a6882",
             accent="#2a67d1", accent2="#1f55b8", btn1="#2a67d1", btn2="#1f55b8", soft="#e9f0ff", ok="#17702f", okbg="#e5f5ea",
             warn="#8a5200", warnbg="#fff3d6", err="#b3261e", errbg="#fdeceb", tile="#f6f8fd")
DARK = dict(bg="#0d1320", card="#151e30", line="#26334d", text="#e8eefc", muted="#97a6c4",
            accent="#5a92f5", accent2="#3f74d6", btn1="#3d6fd0", btn2="#2f5fb8", soft="#1c2a46", ok="#62d483", okbg="#12301f",
            warn="#ffc75e", warnbg="#3a2e12", err="#ff8a80", errbg="#3d1a1a", tile="#1a2438")


def step_title(text):
    """'1. Choose a drive' -> 'Choose a drive' (the number is shown in a round badge)."""
    return re.sub(r"^\s*\d+\.\s*", "", text)


def stylesheet(c):
    return f"""
    QWidget#content {{ background: {c['bg']}; }}
    QScrollArea {{ background: {c['bg']}; border: 0; }}
    QLabel {{ color: {c['text']}; background: transparent; }}
    QFrame#hero {{ border-radius: 16px;
        background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 #3f86f5, stop:1 #1b47a8); }}
    QFrame#hero QLabel {{ color: white; }}
    QLabel#tagline {{ color: #dbe7ff; }}
    QLabel#version {{ color: white; background: rgba(255,255,255,0.20); border-radius: 9px; padding: 1px 9px; }}
    QFrame#hero QComboBox {{ background: rgba(255,255,255,0.18); color: white;
        border: 1px solid rgba(255,255,255,0.40); border-radius: 8px; padding: 5px 10px; min-width: 120px; }}
    QFrame#hero QComboBox QAbstractItemView {{ background: {c['card']}; color: {c['text']}; }}
    QFrame#card {{ background: {c['card']}; border: 1px solid {c['line']}; border-radius: 14px; }}
    QLabel#badge {{ background: {c['btn1']}; color: white; border-radius: 13px; font-weight: bold; }}
    QLabel#stepTitle {{ font-weight: bold; }}
    QLabel#muted {{ color: {c['muted']}; }}
    QComboBox {{ background: {c['card']}; color: {c['text']}; border: 1px solid {c['line']};
        border-radius: 8px; padding: 6px 10px; }}
    QComboBox QAbstractItemView {{ background: {c['card']}; color: {c['text']};
        selection-background-color: {c['soft']}; selection-color: {c['text']}; }}
    QCheckBox {{ color: {c['text']}; spacing: 8px; padding: 3px 0; }}
    QPushButton {{ background: {c['card']}; color: {c['text']}; border: 1px solid {c['line']};
        border-radius: 9px; padding: 7px 14px; }}
    QPushButton:hover {{ background: {c['soft']}; }}
    QPushButton:focus, QComboBox:focus {{ border: 2px solid {c['accent']}; }}
    QCheckBox:focus {{ background: {c['soft']}; border-radius: 6px; }}
    QTreeWidget:focus {{ border: 2px solid {c['accent']}; }}
    QPushButton:disabled {{ color: {c['muted']}; }}
    QPushButton#scan {{ border: 1.5px solid {c['accent']}; color: {c['accent']}; font-weight: bold; padding: 9px; }}
    QPushButton#clean {{ background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 {c['btn1']}, stop:1 {c['btn2']});
        color: white; border: 0; font-weight: bold; padding: 12px; border-radius: 10px; }}
    QPushButton#clean:hover {{ background: {c['btn2']}; }}
    QPushButton#clean:disabled {{ background: {c['line']}; color: {c['muted']}; }}
    QPushButton#link {{ border: 0; background: transparent; color: {c['accent']}; text-align: left; padding: 2px 0; }}
    QFrame#tile {{ background: {c['tile']}; border: 1px solid {c['line']}; border-radius: 10px; }}
    QLabel#tileNum {{ font-weight: bold; color: {c['accent']}; }}
    QLabel#tileText {{ color: {c['muted']}; }}
    QLabel#total {{ font-weight: bold; }}
    QLabel#total[kind="ok"] {{ color: {c['ok']}; }}
    QLabel#warning {{ background: {c['warnbg']}; color: {c['warn']}; border-radius: 9px; padding: 8px 10px; }}
    QLabel#status {{ border-radius: 9px; padding: 9px 12px; }}
    QLabel#status[kind="ok"] {{ background: {c['okbg']}; color: {c['ok']}; font-weight: bold; }}
    QLabel#status[kind="err"] {{ background: {c['errbg']}; color: {c['err']}; }}
    QLabel#status[kind="info"] {{ background: {c['soft']}; color: {c['text']}; }}
    QLabel#driveInfo[kind="safe"] {{ color: {c['accent']}; }}
    QLabel#driveInfo[kind="warn"] {{ color: {c['warn']}; }}
    QLabel#driveInfo[kind="path"] {{ color: {c['muted']}; }}
    QProgressBar {{ background: {c['line']}; border: 0; border-radius: 5px; }}
    QProgressBar::chunk {{ background: {c['accent']}; border-radius: 5px; }}
    QListWidget {{ background: {c['tile']}; color: {c['text']}; border: 1px solid {c['line']}; border-radius: 8px; }}
    """


def resource(*parts):
    base = getattr(sys, "_MEIPASS", os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
    return os.path.join(base, *parts)


def default_language():
    code = QLocale.system().name()[:2].lower()
    return code if code in LANGUAGES else "en"


def want_dark(app):
    theme = os.environ.get("DOTCLEANER_THEME", "")
    if theme in ("dark", "light"):
        return theme == "dark"
    hints = app.styleHints()
    if hasattr(hints, "colorScheme"):
        return hints.colorScheme() == Qt.ColorScheme.Dark
    return app.palette().color(QPalette.Window).lightness() < 128


def set_kind(widget, kind):
    """Change a dynamic style property and re-apply the style sheet."""
    widget.setProperty("kind", kind)
    widget.style().unpolish(widget)
    widget.style().polish(widget)


def scaled_font(widget, factor, bold=False):
    f = widget.font()
    f.setPointSizeF(f.pointSizeF() * factor)
    f.setBold(bold)
    widget.setFont(f)


def auto_clean(path, windows=False, keep_trash=False, undo_root=None):
    """Scan and clean one drive without asking (the "clean new drives" option).
    Returns (path, kind, result): kind is "clean" (nothing to delete), "trash" (the Trash holds
    files: nothing is deleted, the person decides) or "done"."""
    root = core.check_target(path)
    res = core.scan(root, windows=windows, keep_trash=keep_trash)
    if not res.items:
        return path, "clean", None
    if res.trash_files:
        return path, "trash", res
    if undo_root:
        core.backup_items(res, undo_root, drive=os.path.basename(root.rstrip(os.sep)) or root)
    out = core.clean(res)
    out.scan = res                                 # for the report
    return path, "done", out


def build_report(drive, scan, clean, auto):
    """Plain-text report of one cleaning: what was deleted, from which drive, when."""
    lines = [f"Dotcleaner {core.VERSION}", time.strftime("%Y-%m-%d %H:%M:%S"),
             f"Drive: {drive}" + ("  (automatic)" if auto else ""),
             f"Deleted: {clean.deleted} item(s), {core.human_size(clean.freed)} freed",
             f"Left: {len(clean.left)}", ""]
    for i in sorted(scan.items, key=lambda x: x.path):
        lines.append(os.path.relpath(i.path, scan.root) + (os.sep if i.is_dir else ""))
    return "\n".join(lines) + "\n"


def remind_step(state, used, big=50 * 1024 * 1024, quiet_polls=2):
    """One look at a drive's used space. state = dict kept by the caller for that drive.
    True once when a big write (>= big bytes) has stopped for quiet_polls looks in a row."""
    last = state.get("last")
    state["last"] = used
    if last is None:
        return False
    if used > last:
        state["grown"] = state.get("grown", 0) + (used - last)
        state["quiet"] = 0
        return False
    if used < last:
        state["grown"] = 0
        state["quiet"] = 0
        return False
    if state.get("grown", 0) >= big:
        state["quiet"] = state.get("quiet", 0) + 1
        if state["quiet"] >= quiet_polls:
            state["grown"] = 0
            state["quiet"] = 0
            return True
    return False


class Bridge(QObject):
    """Carries results and progress from worker threads back to the window."""
    done = Signal(str, object)
    progress = Signal(int, int)


class MainWindow(QWidget):
    def __init__(self, settings=None):
        super().__init__()
        self.settings = settings or QSettings("Shadowix84", "dotcleaner")
        self.lang = self.settings.value("language", default_language())
        if self.lang not in LANGUAGES:
            self.lang = "en"
        self.setAcceptDrops(True)
        self.busy = False
        self._remind = {}
        self._known = None                        # drives seen by the watcher (None = take a baseline)
        self._polling = False
        self._auto_queue = []
        self.last_scan = None
        self.extra_paths = []                     # folders added with "Other folder…"
        self._statuses = []
        self.bridge = Bridge()
        self.bridge.done.connect(self._on_done)
        self.bridge.progress.connect(self._on_progress)
        app = QApplication.instance()
        self.colors = DARK if (app is not None and want_dark(app)) else LIGHT
        self.setStyleSheet(stylesheet(self.colors))
        self._build()
        self._shortcuts()
        self.refresh_drives()
        self.retranslate()
        self.watch_timer = QTimer(self)
        self.watch_timer.setInterval(3000)
        self.watch_timer.timeout.connect(self._poll_drives)
        self.watch_timer.start()

    def _shortcuts(self):
        """Keyboard shortcuts (Ctrl is Cmd on a Mac): each one presses the button, so it follows its enabled state."""
        def press(button):
            return lambda: button.click() if button.isEnabled() and button.isVisible() else None
        for keys, button in (("Ctrl+Return", self.scan_btn), ("Ctrl+Enter", self.scan_btn),
                             ("Ctrl+Shift+Return", self.clean_btn), ("Ctrl+Shift+Enter", self.clean_btn),
                             ("Ctrl+Shift+H", self.history_btn), ("F5", self.refresh_btn)):
            QShortcut(QKeySequence(keys), self, activated=press(button))
        self.shortcut_hints = {self.scan_btn: "Ctrl+Return", self.clean_btn: "Ctrl+Shift+Return",
                               self.history_btn: "Ctrl+Shift+H", self.refresh_btn: "F5"}

    # ------------------------------------------------------------ layout --
    def _card(self, parent_layout, number):
        card = QFrame()
        card.setObjectName("card")
        lay = QVBoxLayout(card)
        lay.setContentsMargins(16, 14, 16, 14)
        lay.setSpacing(8)
        head = QHBoxLayout()
        head.setSpacing(10)
        badge = QLabel(str(number))
        badge.setObjectName("badge")
        badge.setFixedSize(26, 26)
        badge.setAlignment(Qt.AlignCenter)
        title = QLabel()
        title.setObjectName("stepTitle")
        scaled_font(title, 1.12, bold=True)
        head.addWidget(badge)
        head.addWidget(title, 1)
        lay.addLayout(head)
        parent_layout.addWidget(card)
        return title, lay

    def _muted(self, wrap=True):
        lbl = QLabel()
        lbl.setObjectName("muted")
        lbl.setWordWrap(wrap)
        return lbl

    def _build(self):
        self.setWindowIcon(QIcon(resource("assets", "icon.png")))
        self.setMinimumWidth(640)
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        self._scroll = QScrollArea()
        self._scroll.setWidgetResizable(True)
        self._scroll.setFrameShape(QFrame.NoFrame)
        content = QWidget()
        content.setObjectName("content")
        root = QVBoxLayout(content)
        root.setContentsMargins(18, 18, 18, 14)
        root.setSpacing(12)
        self._scroll.setWidget(content)
        outer.addWidget(self._scroll)

        # Hero: icon, name, version, tagline, language menu
        hero = QFrame()
        hero.setObjectName("hero")
        hl = QHBoxLayout(hero)
        hl.setContentsMargins(18, 16, 18, 16)
        hl.setSpacing(14)
        logo = QLabel()
        pm = QPixmap(resource("assets", "icon.png"))
        if not pm.isNull():
            logo.setPixmap(pm.scaled(58, 58, Qt.KeepAspectRatio, Qt.SmoothTransformation))
        hl.addWidget(logo, 0, Qt.AlignTop)
        titles = QVBoxLayout()
        titles.setSpacing(3)
        row = QHBoxLayout()
        row.setSpacing(8)
        name = QLabel("Dotcleaner")
        scaled_font(name, 1.8, bold=True)
        version = QLabel(core.VERSION)
        version.setObjectName("version")
        row.addWidget(name)
        row.addWidget(version, 0, Qt.AlignVCenter)
        row.addStretch(1)
        self.tagline = QLabel()
        self.tagline.setObjectName("tagline")
        self.tagline.setWordWrap(True)
        titles.addLayout(row)
        titles.addWidget(self.tagline)
        hl.addLayout(titles, 1)
        langbox = QVBoxLayout()
        langbox.setSpacing(3)
        self.lang_label = QLabel()
        self.lang_combo = QComboBox()
        for code, label in LANGUAGES.items():
            self.lang_combo.addItem(label, code)
        self.lang_combo.setCurrentIndex(list(LANGUAGES).index(self.lang))
        self.lang_combo.currentIndexChanged.connect(self._on_language)
        langbox.addWidget(self.lang_label)
        langbox.addWidget(self.lang_combo)
        langbox.addStretch(1)
        hl.addLayout(langbox)
        root.addWidget(hero)

        # 1. Choose a drive
        self.t_drive, lay = self._card(root, 1)
        row = QHBoxLayout()
        self.drive_combo = QComboBox()
        self.drive_combo.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        self.drive_combo.currentIndexChanged.connect(self._on_drive_changed)
        self.refresh_btn = QPushButton()
        self.refresh_btn.clicked.connect(self.refresh_drives)
        self.other_btn = QPushButton()
        self.other_btn.clicked.connect(self._choose_folder)
        row.addWidget(self.drive_combo, 1)
        row.addWidget(self.refresh_btn)
        row.addWidget(self.other_btn)
        lay.addLayout(row)
        self.drive_info = QLabel()
        self.drive_info.setObjectName("driveInfo")
        self.drive_info.setWordWrap(True)
        lay.addWidget(self.drive_info)

        # 2. Options
        self.t_options, lay = self._card(root, 2)
        self.opt_windows = QCheckBox()
        self.opt_trash = QCheckBox()
        self.opt_eject = QCheckBox()
        self.opt_windows.setChecked(self.settings.value("windows", False, type=bool))
        self.opt_trash.setChecked(self.settings.value("keep_trash", False, type=bool))
        self.opt_eject.setChecked(self.settings.value("eject", True, type=bool))
        for cb in (self.opt_windows, self.opt_trash, self.opt_eject):
            cb.toggled.connect(self._on_options)
            lay.addWidget(cb)
        self.opt_remind = QCheckBox()
        self.opt_remind.toggled.connect(self._on_remind)
        lay.addWidget(self.opt_remind)
        self.opt_watch = QCheckBox()               # off at every start: it is asked again each time
        self.opt_watch.toggled.connect(self._on_watch)
        lay.addWidget(self.opt_watch)

        # 3. Scan
        self.t_scan, lay = self._card(root, 3)
        self.scan_btn = QPushButton()
        self.scan_btn.setObjectName("scan")
        self.scan_btn.setCursor(Qt.PointingHandCursor)
        self.scan_btn.clicked.connect(self.start_scan)
        lay.addWidget(self.scan_btn)
        self.ready = self._muted()
        lay.addWidget(self.ready)
        self.found_title = self._muted(False)
        lay.addWidget(self.found_title)
        self.results = QWidget()
        tiles = QHBoxLayout(self.results)
        tiles.setContentsMargins(0, 0, 0, 0)
        tiles.setSpacing(8)
        self.rows = {}
        for cat in CATEGORIES:
            tile = QFrame()
            tile.setObjectName("tile")
            tl = QVBoxLayout(tile)
            tl.setContentsMargins(12, 8, 12, 9)
            tl.setSpacing(1)
            num, text = QLabel(), QLabel()
            num.setObjectName("tileNum")
            scaled_font(num, 1.7, bold=True)
            text.setObjectName("tileText")
            text.setWordWrap(True)
            scaled_font(text, 0.88)
            tl.addWidget(num)
            tl.addWidget(text)
            tl.addStretch(1)
            tiles.addWidget(tile, 1)
            self.rows[cat] = (num, text, tile)
        lay.addWidget(self.results)
        self.total = QLabel()
        self.total.setObjectName("total")
        self.total.setWordWrap(True)
        lay.addWidget(self.total)
        self.warning = QLabel()
        self.warning.setObjectName("warning")
        self.warning.setWordWrap(True)
        lay.addWidget(self.warning)
        self.list_btn = QPushButton()
        self.list_btn.setObjectName("link")
        self.list_btn.setCursor(Qt.PointingHandCursor)
        self.list_btn.clicked.connect(self._toggle_list)
        lay.addWidget(self.list_btn)
        self.item_list = QTreeWidget()           # files to delete, grouped by folder
        self.item_list.setHeaderHidden(True)
        self.item_list.setMinimumHeight(150)
        lay.addWidget(self.item_list)

        # 4. Clean
        self.t_clean, lay = self._card(root, 4)
        self.clean_btn = QPushButton()
        self.clean_btn.setObjectName("clean")
        scaled_font(self.clean_btn, 1.1, bold=True)
        self.clean_btn.setCursor(Qt.PointingHandCursor)
        self.clean_btn.clicked.connect(self.start_clean)
        lay.addWidget(self.clean_btn)
        self.progress = QProgressBar()
        self.progress.setTextVisible(False)
        self.progress.setFixedHeight(10)
        lay.addWidget(self.progress)
        self.status = QLabel()
        self.status.setObjectName("status")
        self.status.setWordWrap(True)
        self.status.setTextFormat(Qt.RichText)
        lay.addWidget(self.status)
        self.untouched = self._muted()
        lay.addWidget(self.untouched)

        # Footer: Help · version · Quit
        foot = QHBoxLayout()
        self.help_btn = QPushButton()
        self.help_btn.clicked.connect(self.show_help)
        self.about = self._muted(False)
        self.about.setAlignment(Qt.AlignCenter)
        self.history_btn = QPushButton()
        self.history_btn.clicked.connect(self.show_history)
        self.quit_btn = QPushButton()
        self.quit_btn.clicked.connect(self.close)
        foot.addWidget(self.help_btn)
        foot.addWidget(self.history_btn)
        foot.addWidget(self.about, 1)
        foot.addWidget(self.quit_btn)
        root.addLayout(foot)
        root.addStretch(1)
        self._clear_results()
        self._set_busy(False)
        self.resize(720, 860)

    # -------------------------------------------------------- translation --
    def t(self, key, **kw):
        return tr(self.lang, key, **kw)

    def size_text(self, n):
        units, dec = UNITS[self.lang]
        return core.human_size(n, units, dec)

    def retranslate(self):
        self.setWindowTitle("Dotcleaner")
        self.tagline.setText(self.t("tagline"))
        self.lang_label.setText(self.t("language"))
        self.t_drive.setText(step_title(self.t("step_drive")))
        self.refresh_btn.setText("⟳  " + self.t("refresh"))
        self.other_btn.setText(self.t("other_folder"))
        self.t_options.setText(step_title(self.t("step_options")))
        self.opt_windows.setText(self.t("opt_windows"))
        self.opt_trash.setText(self.t("opt_trash"))
        self.opt_eject.setText(self.t("opt_eject"))
        self.opt_watch.setText(self.t("opt_watch"))
        self.opt_remind.setText(self.t("opt_remind"))
        self.drive_combo.setToolTip(self.t("drop_hint"))
        self.t_scan.setText(step_title(self.t("step_scan")))
        self.scan_btn.setText(self.t("scan_btn"))
        self.ready.setText(self.t("ready"))
        self.found_title.setText(self.t("found_title").upper())
        self.t_clean.setText(step_title(self.t("step_clean")))
        self.clean_btn.setText(self.t("clean_btn"))
        self.untouched.setText("🛡  " + self.t("untouched"))
        self.help_btn.setText(self.t("help"))
        self.history_btn.setText(self.t("history_btn"))
        self.quit_btn.setText(self.t("quit"))
        self.about.setText(self.t("about", version=core.VERSION))
        for button, keys in self.shortcut_hints.items():
            button.setToolTip(QKeySequence(keys).toString(QKeySequence.NativeText))
        self.drive_combo.setAccessibleName(self.t("step_drive"))
        self.lang_combo.setAccessibleName(self.t("language"))
        self.item_list.setAccessibleName(self.t("found_title"))
        self.progress.setAccessibleName(self.t("step_clean"))
        self.status.setAccessibleName("Dotcleaner")
        self._update_drive_info()
        self._render_scan()
        self._update_list_button()
        self._render_status()

    def _on_language(self, index):
        self.lang = self.lang_combo.itemData(index)
        self.settings.setValue("language", self.lang)
        self.retranslate()

    def set_language(self, code):
        self.lang_combo.setCurrentIndex(list(LANGUAGES).index(code))

    # -------------------------------------------------------------- drives --
    def refresh_drives(self):
        current = self.selected_path()
        self.drive_combo.blockSignals(True)
        self.drive_combo.clear()
        for d in core.list_drives():
            details = ", ".join(x for x in (d.fs, self.size_text(d.size) if d.size else "") if x)
            label = f"{d.name}   —   {details}" if details else d.name
            self.drive_combo.addItem(("🛡  " if d.safe_mode else "💾  ") + label, d.path)
        for p in self.extra_paths:
            if os.path.isdir(p) and self.drive_combo.findData(p) < 0:
                self.drive_combo.addItem("📁  " + p, p)
        idx = self.drive_combo.findData(current) if current else -1
        self.drive_combo.setCurrentIndex(idx if idx >= 0 else (0 if self.drive_combo.count() else -1))
        self.drive_combo.blockSignals(False)
        self._on_drive_changed()

    def add_folder(self, path):
        path = os.path.realpath(path)
        if path not in self.extra_paths:
            self.extra_paths.append(path)
        self.refresh_drives()
        self.drive_combo.setCurrentIndex(self.drive_combo.findData(path))

    def _choose_folder(self):
        start = "/Volumes" if core.SYSTEM == "Darwin" else ""
        path = QFileDialog.getExistingDirectory(self, self.t("choose_folder_title"), start)
        if path:
            self.add_folder(path)

    def selected_path(self):
        return self.drive_combo.currentData() if self.drive_combo.count() else None

    def _on_drive_changed(self, *_):
        self._clear_results()
        self._update_drive_info()

    def _update_drive_info(self):
        path = self.selected_path()
        if not path:
            self.drive_info.setText("⚠  " + self.t("no_drive"))
            set_kind(self.drive_info, "warn")
        elif core.is_mac_disk(path):
            self.drive_info.setText("🛡  " + self.t("safe_mode"))
            set_kind(self.drive_info, "safe")
        else:
            self.drive_info.setText(path)
            set_kind(self.drive_info, "path")

    def _on_options(self, *_):
        self.settings.setValue("windows", self.opt_windows.isChecked())
        self.settings.setValue("keep_trash", self.opt_trash.isChecked())
        self.settings.setValue("eject", self.opt_eject.isChecked())
        self._clear_results()

    # --------------------------------------------------------- drag and drop --
    def dragEnterEvent(self, event):
        if event.mimeData().hasUrls() and not self.busy:
            event.acceptProposedAction()

    def dropEvent(self, event):
        for url in event.mimeData().urls():
            path = url.toLocalFile()
            if path and os.path.isdir(path):
                self.add_folder(path)
                event.acceptProposedAction()
                return

    # ------------------------------------------------------------ history --
    def data_dir(self):
        """Where the history and the last report are kept: next to the settings file when the settings
        are a plain file (tests), else the app's own data folder (the registry has no folder)."""
        if self.settings.format() == QSettings.IniFormat:
            return os.path.dirname(self.settings.fileName()) or "."
        base = QStandardPaths.writableLocation(QStandardPaths.AppDataLocation)
        return base or os.path.join(os.path.expanduser("~"), ".dotcleaner")

    def history_path(self):
        return os.path.join(self.data_dir(), "dotcleaner-history.jsonl")

    def record_history(self, drive, items, size, auto):
        try:
            os.makedirs(os.path.dirname(self.history_path()) or ".", exist_ok=True)
            with open(self.history_path(), "a", encoding="utf-8") as f:
                f.write(json.dumps({"t": int(time.time()), "drive": drive, "items": items,
                                    "size": size, "auto": bool(auto)}) + "\n")
        except OSError:
            pass                                   # a log that cannot be written never stops a cleaning

    def history_lines(self, limit=60):
        try:
            with open(self.history_path(), encoding="utf-8") as f:
                rows = [json.loads(x) for x in f if x.strip()]
        except (OSError, ValueError):
            rows = []
        lines = []
        if rows:
            lines += [self.t("history_total", n=len(rows), items=items_text(self.lang, sum(int(r.get("items", 0)) for r in rows)),
                             size=self.size_text(sum(int(r.get("size", 0)) for r in rows))), ""]
        for r in reversed(rows[-limit:]):
            when = time.strftime("%Y-%m-%d %H:%M", time.localtime(r.get("t", 0)))
            auto = "  [" + self.t("history_auto") + "]" if r.get("auto") else ""
            lines.append(f"{when}   {r.get('drive', '?')}: {items_text(self.lang, int(r.get('items', 0)))}"
                         f" ({self.size_text(int(r.get('size', 0)))}){auto}")
        return lines

    def report_path(self):
        return os.path.join(self.data_dir(), "dotcleaner-last-report.txt")

    def save_report(self, drive, clean, auto):
        scan = getattr(clean, "scan", None)
        if scan is None:
            return
        try:
            os.makedirs(os.path.dirname(self.report_path()) or ".", exist_ok=True)
            with open(self.report_path(), "w", encoding="utf-8") as f:
                f.write(build_report(drive, scan, clean, auto))
        except OSError:
            pass

    def show_history(self):
        box = QMessageBox(self)
        box.setWindowTitle(self.t("history_title"))
        box.setText(self.t("history_title"))
        box.setInformativeText("\n".join(self.history_lines()) or self.t("history_empty"))
        save = box.addButton(self.t("report_btn"), QMessageBox.ActionRole)
        undo = box.addButton(self.t("undo_btn"), QMessageBox.ActionRole)
        undo.setEnabled(core.latest_backup(self.data_dir()) is not None and not self.busy)
        box.addButton(QMessageBox.Close)
        box.exec()
        if box.clickedButton() is save:
            self.export_report()
        elif box.clickedButton() is undo:
            self.undo_last()

    def maybe_show_news(self, modal=True):
        """After an update (not on the very first start), show what is new once. Returns the text shown, or None."""
        seen = self.settings.value("seen_version", "")
        self.settings.setValue("seen_version", core.VERSION)
        entry = NEWS.get(core.VERSION)
        if not seen or seen == core.VERSION or not entry:
            return None
        text = "\n\n".join("•  " + line for line in entry.get(self.lang) or entry["en"])
        if modal:
            QMessageBox.information(self, self.t("news_title", version=core.VERSION), text)
        return text

    def undo_last(self):
        out = core.restore_backup(self.data_dir())
        if out is None:
            QMessageBox.information(self, self.t("undo_btn"), self.t("undo_none"))
            return False
        restored, skipped, drive = out
        self.refresh_drives()
        self._show_status("undo_done", {"drive": drive or "?", "items": restored})
        return True

    def export_report(self, dest=None):
        if not os.path.exists(self.report_path()):
            QMessageBox.information(self, self.t("report_title"), self.t("report_none"))
            return False
        if dest is None:
            dest, _ = QFileDialog.getSaveFileName(self, self.t("report_title"),
                                                  os.path.join(os.path.expanduser("~"), "dotcleaner-report.txt"),
                                                  "Text (*.txt)")
        if not dest:
            return False
        shutil.copyfile(self.report_path(), dest)
        return True

    def _notify(self, key, kw):
        """System notification (when the desktop has one) for a cleaning done in the background."""
        if not QSystemTrayIcon.isSystemTrayAvailable():
            return
        if getattr(self, "tray", None) is None:
            self.tray = QSystemTrayIcon(QIcon(resource("assets", "icon.png")), self)
        self.tray.show()
        kw = dict(kw)
        if isinstance(kw.get("items"), int):
            kw["items"] = items_text(self.lang, kw["items"])
        if isinstance(kw.get("size"), int):
            kw["size"] = self.size_text(kw["size"])
        self.tray.showMessage("Dotcleaner", self.t(key, **kw), QSystemTrayIcon.Information, 6000)

    # ------------------------------------------------- automatic cleaning --
    def _on_watch(self, on):
        self._known = None                         # next look = baseline: drives already here are left alone
        self._auto_queue = []
        if not on:
            if getattr(self, "tray", None) is not None:
                self.tray.hide()
            return
        box = QMessageBox(self)
        box.setIcon(QMessageBox.Question)
        box.setWindowTitle(self.t("watch_title"))
        box.setText(self.t("watch_title"))
        box.setInformativeText(self.t("watch_text"))
        box.setStandardButtons(QMessageBox.Yes | QMessageBox.No)
        box.setDefaultButton(QMessageBox.No)
        if box.exec() != QMessageBox.Yes:
            self.opt_watch.blockSignals(True)
            self.opt_watch.setChecked(False)
            self.opt_watch.blockSignals(False)

    def _on_remind(self, on):
        self._remind = {}

    def _poll_drives(self):
        if not (self.opt_watch.isChecked() or self.opt_remind.isChecked()) or self._polling:
            return
        self._polling = True
        want_used = self.opt_remind.isChecked()

        def work():
            try:
                paths = [d.path for d in core.list_drives()]
                used = {}
                if want_used:
                    for p in paths:
                        try:
                            used[p] = shutil.disk_usage(p).used
                        except OSError:
                            pass
            except Exception:
                paths, used = None, {}
            self.bridge.done.emit("drives", (paths, used))
        threading.Thread(target=work, daemon=True).start()

    def _on_drives(self, result):
        self._polling = False
        paths, used = result
        if paths is None:
            return
        if self.opt_remind.isChecked():
            for p in list(self._remind):
                if p not in paths:
                    del self._remind[p]
            for p, u in used.items():
                if remind_step(self._remind.setdefault(p, {}), u):
                    name = self._drive_name(p)
                    self._show_status("remind_text", {"drive": name})
                    self._notify("remind_text", {"drive": name})
                    QApplication.alert(self)
        if not self.opt_watch.isChecked():
            return
        new = [] if self._known is None else [p for p in paths if p not in self._known]
        self._known = set(paths)
        if new:
            self._auto_queue += new
            if not self.busy:
                self.refresh_drives()
        self._auto_next()

    def _auto_next(self):
        if self.busy or not self._auto_queue or not self.opt_watch.isChecked():
            return
        path = self._auto_queue.pop(0)
        windows, keep = self.opt_windows.isChecked(), self.opt_trash.isChecked()
        self._set_busy(True, "scanning")
        undo = self.data_dir()
        self._run("auto", lambda: auto_clean(path, windows, keep, undo))

    # ------------------------------------------------------------- results --
    def _hide_scan(self):
        for w in (self.found_title, self.results, self.total, self.warning, self.list_btn, self.item_list):
            w.hide()

    def _clear_results(self):
        self.last_scan = None
        self._statuses = []
        self._hide_scan()
        self.warning.setText("")
        self.item_list.clear()
        self.status.setText("")
        self.status.hide()
        self.ready.show()

    def _render_scan(self):
        res = self.last_scan
        if res is None:
            return
        self.ready.hide()
        if not res.items:
            self._hide_scan()
            self.total.setText("✓  " + self.t("already_clean"))
            set_kind(self.total, "ok")
            self.total.show()
            return
        for cat in CATEGORIES:
            n = res.count(cat)
            num, text, tile = self.rows[cat]
            num.setText(str(n))
            text.setText(self.t("cat_" + cat))
            tile.setVisible(n > 0)
        self.found_title.show()
        self.results.show()
        self.total.setText(self.t("total", items=items_text(self.lang, len(res.items)),
                                  size=self.size_text(res.total_size)))
        set_kind(self.total, "")
        self.total.show()
        if res.trash_files:
            self.warning.setText("⚠  " + self.t("trash_warning", n=res.trash_files))
            self.warning.show()
        else:
            self.warning.hide()
        self.list_btn.show()

    def _fill_list(self):
        res = self.last_scan
        self.item_list.clear()
        if res:
            groups = {}
            for i in res.items:
                rel = os.path.relpath(i.path, res.root)
                folder, name = os.path.split(rel)
                groups.setdefault(folder, []).append(name + (os.sep if i.is_dir else ""))
            for folder in sorted(groups):
                names = sorted(groups[folder])
                top = QTreeWidgetItem(self.item_list, [f"{folder or os.sep}   ({len(names)})"])
                for n in names:
                    QTreeWidgetItem(top, [n])
            self.item_list.expandAll()

    def _toggle_list(self):
        if self.item_list.isVisible():
            self.item_list.hide()
        else:
            self._fill_list()
            self.item_list.show()
        self._update_list_button()

    def _update_list_button(self):
        self.list_btn.setText(("▾  " + self.t("hide_list")) if self.item_list.isVisible()
                              else ("▸  " + self.t("show_list")))

    def _show_status(self, key, kw=None, error=False, append=False):
        entry = (key, dict(kw or {}), error)
        self._statuses = self._statuses + [entry] if append else [entry]
        self._render_status()

    def _render_status(self):
        lines, kind = [], "info"
        for key, kw, error in self._statuses:
            kw = dict(kw)
            for k in ("items", "left"):
                if isinstance(kw.get(k), int):
                    kw[k] = items_text(self.lang, kw[k])
            if isinstance(kw.get("size"), int):
                kw["size"] = self.size_text(kw["size"])
            text = self.t(key, **kw).replace("&", "&amp;").replace("<", "&lt;").replace("\n", "<br>")
            if error:
                kind = "err"
            elif key in ("done", "ejected", "already_clean", "watch_done", "watch_clean", "remind_text", "undo_done"):
                text = "✓  " + text
                if kind != "err":
                    kind = "ok"
            lines.append(text)
        self.status.setText("<br>".join(lines))
        self.status.setVisible(bool(lines))
        set_kind(self.status, kind)

    def _show_error(self, message):
        self._statuses = []
        self.status.setText(str(message).replace("&", "&amp;").replace("<", "&lt;"))
        self.status.show()
        set_kind(self.status, "err")

    # ------------------------------------------------------------- actions --
    def _set_busy(self, busy, key=None):
        self.busy = busy
        for w in (self.scan_btn, self.clean_btn, self.drive_combo, self.refresh_btn, self.other_btn,
                  self.opt_windows, self.opt_trash, self.opt_eject, self.opt_watch, self.opt_remind, self.lang_combo):
            w.setEnabled(not busy)
        if busy:
            self.progress.setRange(0, 0)          # moving bar until real progress arrives
        self.progress.setVisible(busy)
        if busy and key:
            self._show_status(key)
        elif not busy and self._statuses and self._statuses[-1][0] in ("scanning", "cleaning"):
            self._statuses = self._statuses[:-1]
            self._render_status()

    def _on_progress(self, n, total):
        if self.busy:
            self.progress.setRange(0, max(total, 1))
            self.progress.setValue(n)

    def _target(self):
        path = self.selected_path()
        if not path:
            self._show_status("choose_first", error=True)
            return None
        try:
            return core.check_target(path)
        except core.TargetError as e:
            self._show_status("err_" + e.code, error=True)
            return None

    def _run(self, tag, fn):
        def work():
            try:
                self.bridge.done.emit(tag, fn())
            except Exception as e:                       # shown, never crashes the app
                self.bridge.done.emit("error", e)
        threading.Thread(target=work, daemon=True).start()

    def _scan_fn(self, root):
        windows, keep = self.opt_windows.isChecked(), self.opt_trash.isChecked()
        return lambda: core.scan(root, windows=windows, keep_trash=keep)

    def start_scan(self):
        root = self._target()
        if root:
            self._clear_results()
            self._set_busy(True, "scanning")
            self._run("scan", self._scan_fn(root))

    def start_clean(self):
        root = self._target()
        if root:
            self._clear_results()
            self._set_busy(True, "scanning")
            self._run("scan_then_clean", self._scan_fn(root))

    def _drive_name(self, path):
        return os.path.basename(path.rstrip("\\/")) or path

    def _on_done(self, tag, result):
        if tag == "drives":                        # background look at the drives: not a task
            self._on_drives(result)
            return
        self._set_busy(False)
        if tag == "error":
            self._show_error(result)
            self._auto_next()
            return
        if tag == "auto":
            path, kind, res = result
            name = self._drive_name(path)
            self._hide_scan()
            if kind == "clean":
                self._show_status("watch_clean", {"drive": name})
            elif kind == "trash":
                self._show_status("watch_trash", {"drive": name}, error=True)
                self._notify("watch_trash", {"drive": name})
            else:
                self.record_history(name, res.deleted, res.freed, True)
                self.save_report(name, res, True)
                self._notify("watch_done", {"drive": name, "items": res.deleted, "size": res.freed})
                self._show_status("watch_done", {"drive": name, "items": res.deleted, "size": res.freed},
                                  error=bool(res.left and not res.only_system_left))
                if not res.left or res.only_system_left:
                    self._maybe_eject(path)
            QApplication.alert(self)
            self._auto_next()
            return
        if tag in ("scan", "scan_then_clean"):
            self.last_scan = result
            self._render_scan()
            if tag == "scan":
                self._show_status("preview_only" if result.items else "already_clean")
                return
            if not result.items:
                self._show_status("already_clean")
                self._maybe_eject(result.root)
                return
            if not self._confirm(result):
                self._show_status("preview_only")
                return
            self._set_busy(True, "cleaning")
            emit = self.bridge.progress.emit

            undo = self.data_dir()
            drive = self._drive_name(self.selected_path() or "")

            def do_clean():
                core.backup_items(result, undo, drive=drive)
                out = core.clean(result, progress=emit)
                out.scan = result
                return out
            self._run("clean", do_clean)
        elif tag == "clean":
            res = result
            if res.deleted:
                self.record_history(self._drive_name(self.selected_path() or ""), res.deleted, res.freed, False)
                self.save_report(self._drive_name(self.selected_path() or ""), res, False)
            if not res.left:
                self._show_status("done", {"items": res.deleted, "size": res.freed})
            elif res.only_system_left:
                self._show_status("came_back", {"left": len(res.left)})
            else:
                self._show_status("partial", {"items": res.deleted, "left": len(res.left)}, error=True)
            self.last_scan = None
            self._hide_scan()
            if not res.left or res.only_system_left:
                self._maybe_eject(self.selected_path())
        elif tag == "eject":
            path, ok = result
            kept = self._statuses
            self.refresh_drives()                          # clears the results and messages
            self._statuses = kept
            self.ready.hide()
            self._show_status("ejected" if ok else "eject_failed", {"drive": self._drive_name(path)},
                              error=not ok, append=True)

    def _maybe_eject(self, path):
        if path and self.opt_eject.isChecked():
            self._set_busy(True)
            self._run("eject", lambda: (path, core.eject(path)))

    def _confirm(self, res):
        box = QMessageBox(self)
        box.setIcon(QMessageBox.Warning)
        box.setWindowTitle(self.t("confirm_title"))
        box.setText(self.t("confirm_title"))
        text = self.t("confirm_text", items=items_text(self.lang, len(res.items)),
                      size=self.size_text(res.total_size), drive=self._drive_name(res.root))
        if res.trash_files:
            text += "\n\n" + self.t("trash_warning", n=res.trash_files)
        box.setInformativeText(text)
        delete = box.addButton(self.t("delete"), QMessageBox.DestructiveRole)
        cancel = box.addButton(self.t("cancel"), QMessageBox.RejectRole)
        box.setDefaultButton(cancel)
        box.exec()
        return box.clickedButton() is delete

    def show_help(self):
        box = QMessageBox(self)
        box.setWindowTitle(self.t("help_title"))
        box.setIconPixmap(QPixmap(resource("assets", "icon.png")).scaled(64, 64, Qt.KeepAspectRatio,
                                                                          Qt.SmoothTransformation))
        box.setText(f"<b>{self.t('help_title')}</b>")
        box.setInformativeText(self.t("help_text") + f"\n\n{REPO_URL}")
        upd = box.addButton(self.t("update_btn"), QMessageBox.ActionRole)
        box.addButton(QMessageBox.Close)
        box.exec()
        if box.clickedButton() is upd:       # the site compares ?v= with the latest release
            QDesktopServices.openUrl(QUrl(f"{SITE_URL}?v={core.VERSION}&lang={self.lang}#download"))


# ------------------------------------------------------------ app setup --
def make_app(argv):
    """QApplication with the same clean look on macOS, Windows and Linux (light or dark)."""
    app = QApplication.instance() or QApplication(argv)
    dark = want_dark(app)
    app.setStyle("Fusion")
    c = DARK if dark else LIGHT
    pal = QPalette()
    for role, key in ((QPalette.Window, "bg"), (QPalette.Base, "card"), (QPalette.AlternateBase, "tile"),
                      (QPalette.Text, "text"), (QPalette.WindowText, "text"), (QPalette.Button, "card"),
                      (QPalette.ButtonText, "text"), (QPalette.Highlight, "accent"),
                      (QPalette.ToolTipBase, "card"), (QPalette.ToolTipText, "text"),
                      (QPalette.PlaceholderText, "muted")):
        pal.setColor(role, QColor(c[key]))
    pal.setColor(QPalette.HighlightedText, QColor("#ffffff"))
    app.setPalette(pal)
    return app


# ------------------------------------------------------------ self-tests --
def _make_demo_card(base):
    card = os.path.join(base, "EASYROMS")
    files = ["roms/gba/Pokemon Emerald.gba", "roms/gba/._Pokemon Emerald.gba", "roms/gba/.DS_Store",
             "roms/snes/Zelda.sfc", "roms/snes/._Zelda.sfc", "roms/psx/Thumbs.db",
             ".Spotlight-V100/Store-V2/db", ".Trashes/501/old.gba", ".fseventsd/0001", "._.Trashes"]
    for f in files:
        p = os.path.join(card, f)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "wb") as fh:
            fh.write(b"x" * 4096)
    return card


def selftest():
    """Builds the window in every language and cleans a temporary card. Exit code 0 = OK."""
    os.environ.setdefault("DOTCLEANER_FS_TYPE", "exfat")
    app = make_app(sys.argv)
    tmp = tempfile.mkdtemp(prefix="dotcleaner-selftest.")
    settings = QSettings(os.path.join(tmp, "settings.ini"), QSettings.IniFormat)
    w = MainWindow(settings)
    keys = set(T["en"])
    for code in LANGUAGES:
        assert set(T[code]) == keys, f"missing translations in {code}: {keys - set(T[code])}"
        w.set_language(code)
        assert w.clean_btn.text() == T[code]["clean_btn"]
    card = _make_demo_card(tmp)
    res = core.scan(core.check_target(card), windows=False)
    assert len(res.items) == 7, f"expected 7 junk items, got {len(res.items)}"
    out = core.clean(res)
    assert out.deleted == 7 and not out.left
    assert os.path.exists(os.path.join(card, "roms/gba/Pokemon Emerald.gba"))
    assert os.path.exists(os.path.join(card, "roms/psx/Thumbs.db"))
    assert not os.path.exists(os.path.join(card, ".Spotlight-V100"))
    # "clean new drives": nothing happens by itself at start, and one drive is cleaned without asking
    assert not w.opt_watch.isChecked()
    card2 = _make_demo_card(os.path.join(tmp, "b"))
    path, kind, out2 = auto_clean(card2)
    assert kind == "trash" and os.path.exists(os.path.join(card2, "._.Trashes")), kind   # files in the Trash: asks the person
    shutil.rmtree(os.path.join(card2, ".Trashes"))
    path, kind, out2 = auto_clean(card2)
    assert kind == "done" and out2.deleted > 0 and not out2.left, (kind, out2)
    assert os.path.exists(os.path.join(card2, "roms/gba/Pokemon Emerald.gba"))
    assert auto_clean(card2)[1] == "clean"
    del w
    app.quit()
    print("SELFTEST OK")
    return 0


def screenshots(out_dir):
    """One PNG per language after a scan of a demo card, plus the 'done' screen (README)."""
    os.environ.setdefault("DOTCLEANER_FS_TYPE", "exfat")
    app = make_app(sys.argv)
    tmp = tempfile.mkdtemp(prefix="dotcleaner-shots.")
    settings = QSettings(os.path.join(tmp, "settings.ini"), QSettings.IniFormat)
    w = MainWindow(settings)
    card = _make_demo_card(tmp)
    w.add_folder(card)
    idx = w.drive_combo.findData(os.path.realpath(card))
    w.drive_combo.setItemText(idx, "💾  EASYROMS   —   exfat, 29.7 GB")
    os.makedirs(out_dir, exist_ok=True)
    w.show()

    def shot(name):
        w.drive_info.setText("/Volumes/EASYROMS")
        set_kind(w.drive_info, "path")
        for _ in range(3):
            app.processEvents()
        # Grab the content itself, at its full height: on a small screen (CI runners) the window
        # would be clipped by the screen size.
        content = w._scroll.widget()
        w._scroll.setWidgetResizable(False)
        for _ in range(2):
            content.resize(720, content.heightForWidth(720) if content.hasHeightForWidth()
                           else content.sizeHint().height())
            app.processEvents()
        content.grab().save(os.path.join(out_dir, name))

    scan = core.scan(core.check_target(card), windows=False)
    for code in LANGUAGES:
        w.set_language(code)
        w.last_scan = scan
        w._render_scan()
        w._show_status("preview_only")
        shot(f"app-{code}.png")
    w.colors = DARK                              # dark theme, same screen as app-en.png / app-fr.png
    w.setStyleSheet(stylesheet(DARK))
    for code in ("en", "fr"):
        w.set_language(code)
        w.last_scan = scan
        w._render_scan()
        w._show_status("preview_only")
        shot(f"app-dark-{code}.png")
    w.set_language("en")
    w.colors = LIGHT
    w.setStyleSheet(stylesheet(LIGHT))
    w._clear_results()
    w.ready.hide()
    w._show_status("done", {"items": len(scan.items), "size": scan.total_size})
    w._show_status("ejected", {"drive": "EASYROMS"}, append=True)
    shot("app-done.png")
    print("screenshots saved in", out_dir)
    return 0


def main():
    if "--selftest" in sys.argv:
        return selftest()
    if "--screenshots" in sys.argv:
        return screenshots(sys.argv[sys.argv.index("--screenshots") + 1])
    if sys.platform == "win32":
        try:
            import ctypes
            ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("Shadowix84.dotcleaner")
        except Exception:
            pass
    app = make_app(sys.argv)
    app.setApplicationName("Dotcleaner")
    app.setOrganizationName("Shadowix84")
    app.setWindowIcon(QIcon(resource("assets", "icon.png")))
    w = MainWindow()
    w.show()
    QTimer.singleShot(600, w.maybe_show_news)
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
