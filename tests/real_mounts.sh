#!/bin/sh
# Console launcher on REAL mounted file systems, firmware by firmware.
#
# Each SD card (or partition) is an ext4 image mounted with a loop device at the
# place the firmware uses: two cards on ArkOS and Knulli, one card split in two
# game partitions, ROCKNIX, muOS, MinUI, TrimUI, Recalbox and a Steam Deck.
# The launcher must clean every card, keep every game, save and BIOS, and leave
# alone a partition that has no games folder.
#
# Needs root (mount, losetup) on Linux:  sudo sh tests/real_mounts.sh [CONSOLE_DIR]
# CONSOLE_DIR defaults to console/ of this repo (it may be an unzipped release).
# Optional: list scenarios to run, e.g. sudo sh tests/real_mounts.sh console arkos split
# DC_SH sets the shell that runs the launcher (default sh), e.g. DC_SH="busybox sh".
set -u
DC_SH=${DC_SH:-sh}

here=$(cd "$(dirname "$0")/.." && pwd)
C=${1:-$here/console}
[ $# -gt 0 ] && shift
C=$(cd "$C" && pwd) || exit 2
SCENARIOS=${*:-arkos preview knulli split rocknix muos minui trimui recalbox deck}

[ "$(id -u)" = 0 ] || { echo "real_mounts.sh: needs root (sudo)" >&2; exit 2; }
[ -f "$C/Dotcleaner.sh" ] || { echo "real_mounts.sh: no Dotcleaner.sh in $C" >&2; exit 2; }

W=$(mktemp -d /tmp/dc-mounts.XXXXXX)
MPS="/roms /roms2 /userdata /storage/roms /storage/games-external /media/SHARE /media/SHARE_1
/media/BOOT /media/GAMES1 /media/GAMES2 /mnt/mmc /mnt/sdcard /mnt/SDCARD /recalbox/share
/run/media/deck/SDCARD"
fails=0
total=0

cleanup() {
  for m in $MPS; do
    while grep -q " $m " /proc/mounts; do umount "$m" || break; done
  done
  for l in $(losetup -a | grep "$W/" | cut -d: -f1); do losetup -d "$l"; done
  for m in $MPS; do [ -d "$m" ] && ! grep -q " $m " /proc/mounts && rm -rf "$m"; done
  rmdir /storage /recalbox /run/media/deck 2>/dev/null
  rm -rf "$W"/*.img "$W/launcher"
}
trap 'cleanup; rm -rf "$W"' EXIT INT TERM

ok()  { total=$((total + 1)); echo "  ok    $*"; }
bad() { total=$((total + 1)); fails=$((fails + 1)); echo "  FAIL  $*"; }

newimg() {   # newimg NAME -> loop device holding a fresh ext4 file system
  truncate -s 32M "$W/$1.img" && mkfs.ext4 -q -F "$W/$1.img" && losetup -f --show "$W/$1.img"
}
mkcard() {   # mkcard CARD GAMESDIR : games, a save, a BIOS, macOS junk, look-alike names
  g=$1/$2
  mkdir -p "$g/gba" "$1/bios" "$1/.Spotlight-V100/Store-V2" "$1/.Trashes/501"
  printf x >"$g/gba/Pokemon.gba";      printf x >"$g/gba/._Pokemon.gba"
  printf x >"$g/gba/Game._beta.gba";   printf x >"$g/gba/.DS_Store"
  printf x >"$g/gba/.save.srm";        printf x >"$1/bios/gba_bios.bin"
  printf x >"$1/.Spotlight-V100/Store-V2/db"; printf x >"$1/.Trashes/501/old.gba"
}
check() {    # check SCENARIO CARD GAMESDIR
  j=$(find "$2" -xdev \( -name '._*' -o -name .DS_Store -o -name .Spotlight-V100 -o -name .Trashes \) | wc -l)
  k=0
  for f in "$3/gba/Pokemon.gba" "$3/gba/Game._beta.gba" "$3/gba/.save.srm" bios/gba_bios.bin; do
    [ -f "$2/$f" ] && k=$((k + 1))
  done
  if [ "$j" -eq 0 ] && [ "$k" -eq 4 ]; then ok "$1: $2 cleaned, 4/4 games, saves and BIOS kept"
  else bad "$1: $2 junk left=$j, kept=$k/4"; fi
}
launch() {   # launch SCENARIO LAUNCHER : run it like the console menu does, no keyboard
  DOTCLEANER_NO_TTY=1 DOTCLEANER_LOG="$W/log" $DC_SH "$2" </dev/null >"$W/out" 2>&1
  rc=$?
  if [ "$rc" -eq 0 ]; then ok "$1: launcher exit 0"
  else bad "$1: launcher exit $rc"; sed 's/^/        /' "$W/out" | tail -n 15; fi
}
copy_launcher() { mkdir -p "$W/launcher" && cp "$C/Dotcleaner.sh" "$W/launcher/"; }

cleanup
for s in $SCENARIOS; do
  echo "== $s"
  case $s in
    arkos)    # ArkOS on an R36S: EASYROMS on /roms, second card on /roms2
      mkdir -p /roms /roms2; mount "$(newimg a1)" /roms; mount "$(newimg a2)" /roms2
      mkdir -p /roms/tools; cp "$C/Dotcleaner.sh" /roms/tools/
      mkcard /roms .; mkcard /roms2 .
      launch "$s" /roms/tools/Dotcleaner.sh; check "$s" /roms .; check "$s" /roms2 . ;;
    preview)  # the preview launcher on a real mount: shows the junk, deletes nothing
      mkdir -p /roms; mount "$(newimg p1)" /roms
      mkdir -p /roms/tools; cp "$C/Dotcleaner-Preview.sh" /roms/tools/
      mkcard /roms .
      launch "$s" /roms/tools/Dotcleaner-Preview.sh
      j=$(find /roms -xdev \( -name '._*' -o -name .DS_Store -o -name .Spotlight-V100 -o -name .Trashes \) | wc -l)
      if [ "$j" -eq 4 ] && [ -f /roms/gba/Pokemon.gba ] && grep -q "Nothing was deleted" "$W/out"; then ok "$s: junk (4 items) and games untouched, says nothing was deleted"
      else bad "$s: junk=$j (expected 4) or message missing"; fi ;;
    knulli)   # Knulli / Batocera, 2 cards: SHARE partitions under /media, SD2 shown as /userdata
      mkdir -p /media/SHARE /media/SHARE_1 /userdata
      mount "$(newimg k1)" /media/SHARE; mount "$(newimg k2)" /media/SHARE_1
      mkcard /media/SHARE roms; mkcard /media/SHARE_1 roms; mkdir -p /media/SHARE_1/system
      mount --bind /media/SHARE_1 /userdata
      mkdir -p /userdata/roms/tools; cp "$C/Dotcleaner.sh" /userdata/roms/tools/
      launch "$s" /userdata/roms/tools/Dotcleaner.sh; check "$s" /media/SHARE roms; check "$s" /media/SHARE_1 roms ;;
    split)    # ONE card split in 2 game partitions, plus a boot partition without games
      truncate -s 96M "$W/split.img"
      printf 'size=16M, type=c\nsize=32M\n,\n' | sfdisk -q "$W/split.img"
      mkdir -p /media/BOOT /media/GAMES1 /media/GAMES2
      sfdisk -d "$W/split.img" | awk -F'[=,]' '/start=/ { gsub(/ /, ""); print $2, $4 }' >"$W/parts"
      i=0
      while read -r st sz; do
        i=$((i + 1))
        lp=$(losetup -f --show -o $((st * 512)) --sizelimit $((sz * 512)) "$W/split.img")
        mkfs.ext4 -q -F "$lp"
        case $i in 1) mount "$lp" /media/BOOT ;; 2) mount "$lp" /media/GAMES1 ;; 3) mount "$lp" /media/GAMES2 ;; esac
      done <"$W/parts"
      printf x >/media/BOOT/._kernel.img
      mkcard /media/GAMES1 roms; mkcard /media/GAMES2 roms; copy_launcher
      launch "$s" "$W/launcher/Dotcleaner.sh"; check "$s" /media/GAMES1 roms; check "$s" /media/GAMES2 roms
      if [ -f /media/BOOT/._kernel.img ]; then ok "$s: boot partition (no games folder) left alone"
      else bad "$s: boot partition was touched"; fi ;;
    rocknix)  # ROCKNIX: second card in /storage/games-external, its roms shown at /storage/roms
      mkdir -p /storage/games-external /storage/roms
      mount "$(newimg r1)" /storage/games-external; mkcard /storage/games-external roms
      mount --bind /storage/games-external/roms /storage/roms; copy_launcher
      launch "$s" "$W/launcher/Dotcleaner.sh"; check "$s" /storage/games-external roms ;;
    muos)     # muOS: SD1 /mnt/mmc + SD2 /mnt/sdcard, games in ROMS, app in MUOS/application
      mkdir -p /mnt/mmc /mnt/sdcard; mount "$(newimg m1)" /mnt/mmc; mount "$(newimg m2)" /mnt/sdcard
      mkcard /mnt/mmc ROMS; mkcard /mnt/sdcard ROMS
      mkdir -p /mnt/mmc/MUOS/application; cp -R "$C/muOS/MUOS/application/Dotcleaner" /mnt/mmc/MUOS/application/
      launch "$s" /mnt/mmc/MUOS/application/Dotcleaner/mux_launch.sh
      check "$s" /mnt/mmc ROMS; check "$s" /mnt/sdcard ROMS ;;
    minui)    # MinUI / NextUI: card on /mnt/SDCARD, games in Roms, tool in Tools/<platform>
      mkdir -p /mnt/SDCARD; mount "$(newimg n1)" /mnt/SDCARD; mkcard /mnt/SDCARD Roms
      mkdir -p /mnt/SDCARD/Tools/tg5040; cp -R "$C/MinUI/Dotcleaner.pak" /mnt/SDCARD/Tools/tg5040/
      launch "$s" /mnt/SDCARD/Tools/tg5040/Dotcleaner.pak/launch.sh; check "$s" /mnt/SDCARD Roms ;;
    trimui)   # TrimUI stock / CrossMix-OS: card on /mnt/SDCARD, games in Roms, app in Apps
      mkdir -p /mnt/SDCARD; mount "$(newimg t1)" /mnt/SDCARD; mkcard /mnt/SDCARD Roms
      mkdir -p /mnt/SDCARD/Apps; cp -R "$C/TrimUI/Apps/Dotcleaner" /mnt/SDCARD/Apps/
      launch "$s" /mnt/SDCARD/Apps/Dotcleaner/launch.sh; check "$s" /mnt/SDCARD Roms ;;
    recalbox) # Recalbox: SHARE partition on /recalbox/share
      mkdir -p /recalbox/share; mount "$(newimg c1)" /recalbox/share; mkcard /recalbox/share roms
      cp "$C/Dotcleaner.sh" /recalbox/share/
      launch "$s" /recalbox/share/Dotcleaner.sh; check "$s" /recalbox/share roms ;;
    deck)     # Steam Deck + EmuDeck: SD card in /run/media/deck/SDCARD, games in Emulation/roms
      mkdir -p /run/media/deck/SDCARD; mount "$(newimg d1)" /run/media/deck/SDCARD
      mkcard /run/media/deck/SDCARD Emulation/roms; copy_launcher
      launch "$s" "$W/launcher/Dotcleaner.sh"; check "$s" /run/media/deck/SDCARD Emulation/roms ;;
    *) bad "unknown scenario: $s" ;;
  esac
  cleanup
done

echo
if [ "$fails" -eq 0 ]; then echo "real_mounts: all $total checks passed"; exit 0; fi
echo "real_mounts: $fails of $total checks FAILED"
exit 1
