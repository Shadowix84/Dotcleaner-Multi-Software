#!/bin/sh
# Starts the Linux app (--selftest, no screen needed) on real, different distributions
# with Docker: every one must say "SELFTEST OK".
# Usage: sh tests/linux_distros.sh PATH_TO_APP x86_64|arm64
set -u
APP=$(cd "$(dirname "$1")" && pwd)/$(basename "$1")
ARCH=${2:-x86_64}
chmod 755 "$APP"
case $ARCH in
  x86_64) IMAGES="ubuntu:20.04 ubuntu:22.04 ubuntu:24.04 debian:11 debian:12 fedora:latest almalinux:8 almalinux:9 opensuse/leap:15.6" ;;
  arm64)  IMAGES="ubuntu:20.04 ubuntu:22.04 ubuntu:24.04 debian:11 debian:12 fedora:latest" ;;
  *) echo "unknown arch $ARCH" >&2; exit 2 ;;
esac
APT='apt-get update -qq && apt-get install -y -qq libegl1 libgl1 libxkbcommon0 libfontconfig1 libdbus-1-3 >/dev/null'
fails=0
for img in $IMAGES; do
  case $img in
    debian:11)  # archived: its packages moved to archive.debian.org
      prep='sed -i "s#deb.debian.org/debian-security#archive.debian.org/debian-security#; s#deb.debian.org/debian#archive.debian.org/debian#; /bullseye-updates/d" /etc/apt/sources.list; '$APT ;;
    ubuntu:*|debian:*) prep=$APT ;;
    fedora:*|almalinux:*) prep='dnf -y -q install mesa-libEGL mesa-libGL libxkbcommon fontconfig dbus-libs >/dev/null' ;;
    opensuse/*) prep='zypper -q -n install Mesa-libEGL1 Mesa-libGL1 libxkbcommon0 fontconfig libdbus-1-3 >/dev/null' ;;
  esac
  out=$(docker run --rm -v "$APP:/app:ro" -e QT_QPA_PLATFORM=offscreen "$img" sh -c "$prep && /app --selftest" 2>&1)
  if printf '%s\n' "$out" | grep -q 'SELFTEST OK'; then
    printf '  ok    %s\n' "$img"
  else
    fails=$((fails + 1)); printf '  FAIL  %s\n' "$img"; printf '%s\n' "$out" | tail -n 6 | sed 's/^/          /'
  fi
done
if [ "$fails" -eq 0 ]; then echo "all distributions OK"; else echo "$fails distribution(s) FAILED"; exit 1; fi
