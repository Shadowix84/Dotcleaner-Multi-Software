# Dotcleaner — compatibility

Which console does it work on, and how was it tested? Pick your device for a step-by-step guide:

- [R36S / ArkOS](r36s-arkos.md) · [RG40XXV / Knulli](rg40xxv-knulli.md) · [muOS](rg35xx-muos.md) · [Miyoo / Onion](miyoo-onion.md) · [TrimUI](trimui.md)

| Firmware | Devices (examples) | Start it from | Cards cleaned | Tested |
| --- | --- | --- | --- | --- |
| ArkOS, dArkOS | R36S, RG351, RG353, RGB30 | Ports | `/roms` + `/roms2` | on an R36S, real menu |
| Knulli | RG40XXV, RG35XX, TrimUI Smart Pro | Tools | both `SHARE` cards | on an RG40XXV, real menu |
| Batocera | PC, Raspberry Pi, handhelds | Ports | `/userdata` + other drives | real menu |
| ROCKNIX, AmberELEC, JELOS, EmuELEC, UnofficialOS | RG353, RGB30, Retroid Pocket 5 | Ports | internal + external games | simulated card |
| muOS | RG35XX, RG40XX, TrimUI Brick | Applications | SD1 + SD2 | simulated card |
| MinUI, NextUI | TrimUI Brick / Smart Pro, Miyoo, RG35XX | Tools | the card | simulated card |
| TrimUI stock OS, CrossMix-OS | TrimUI Smart Pro, Brick | Apps | the card | simulated card |
| Onion, spruceOS | Miyoo Mini, Miyoo A30 | Apps | the card | simulated card |
| Recalbox, RetroPie, Lakka | Raspberry Pi, PC | SSH: `sh dotcleaner.sh --console` | `share` / `roms` | simulated card |
| Steam Deck with EmuDeck or RetroDECK | Steam Deck | the Linux app, or the shell | the SD card (`Emulation/roms`) | simulated card |
| Android handhelds | Retroid, AYN Odin, RG556… | put the card in a computer and use the app | — | — |

- **Real menu**: tested with the menu software of the firmware (EmulationStation) running the launcher.
- **Simulated card**: tested with real partitions mounted where that firmware mounts them, the launcher started from its real folder.
- Only the R36S and the RG40XXV were tried on real hardware so far.

Your console is not on the list, or something went wrong? [Tell us](https://github.com/Shadowix84/Dotcleaner-Multi-Software/issues/new?template=device_not_found.yml) with your `dotcleaner.log`.

[Français](README.fr.md) · [Main README](../../README.md)
