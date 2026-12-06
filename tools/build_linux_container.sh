#!/bin/sh
# Builds the Linux app (one file) INSIDE an old distribution, so that it also runs on old
# systems: the app can only run where the glibc is at least the one it was built with.
# It is run by apps.yml in a container:
#   x86_64: AlmaLinux 8        (glibc 2.28: Ubuntu 20.04, Debian 10, RHEL 8 and later)
#   arm64:  Debian 11          (glibc 2.31: Raspberry Pi OS 11, Ubuntu 20.04 and later;
#                               PySide6 6.7.3 is the last one built for glibc < 2.39 on ARM)
# Usage: sh tools/build_linux_container.sh PYSIDE6_REQUIREMENT      (e.g. PySide6-Essentials==6.7.3)
set -eu
PYSIDE=${1:-PySide6-Essentials}
if command -v dnf >/dev/null 2>&1; then
  PY=python3.12
  dnf -y -q install "$PY" "$PY-pip" binutils
  # Libraries Qt needs; PyInstaller copies the ones it finds into the app.
  for p in mesa-libEGL mesa-libGL libxkbcommon libxkbcommon-x11 fontconfig dbus-libs libxcb \
           xcb-util-cursor xcb-util-image xcb-util-keysyms xcb-util-renderutil xcb-util-wm; do
    dnf -y -q install "$p" || echo "note: $p not available here"
  done
else
  PY=python
  # Debian 11 is archived: its packages moved to archive.debian.org
  sed -i 's#deb.debian.org/debian-security#archive.debian.org/debian-security#; s#deb.debian.org/debian#archive.debian.org/debian#; /bullseye-updates/d' \
    /etc/apt/sources.list 2>/dev/null || true
  apt-get update -qq
  for p in binutils libegl1 libgl1 libxkbcommon0 libxkbcommon-x11-0 libfontconfig1 libdbus-1-3 libxcb1 \
           libxcb-cursor0 libxcb-icccm4 libxcb-image0 libxcb-keysyms1 libxcb-render-util0 libxcb-shape0 libxcb-xkb1; do
    apt-get install -y -qq "$p" >/dev/null || echo "note: $p not available here"
  done
fi
"$PY" -m pip install -q "$PYSIDE" pyinstaller
"$PY" -m PyInstaller --noconfirm --onefile --name dotcleaner --add-data "assets/icon.png:assets" app/dotcleaner_gui.py
ldd --version | head -n 1
QT_QPA_PLATFORM=offscreen dist/dotcleaner --selftest
echo "highest glibc symbol the app needs:"
objdump -T dist/dotcleaner | grep -o 'GLIBC_[0-9.]*' | sort -uV | tail -n 1
