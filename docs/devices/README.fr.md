# Dotcleaner — compatibilité

Sur quelle console ça marche, et comment ça a été testé ? Choisissez votre appareil pour un guide pas à pas :

- [R36S / ArkOS](r36s-arkos.fr.md) · [RG40XXV / Knulli](rg40xxv-knulli.fr.md) · [muOS](rg35xx-muos.fr.md) · [Miyoo / Onion](miyoo-onion.fr.md) · [TrimUI](trimui.fr.md)

| Firmware | Appareils (exemples) | Lancer depuis | Cartes nettoyées | Testé |
| --- | --- | --- | --- | --- |
| ArkOS, dArkOS | R36S, RG351, RG353, RGB30 | Ports | `/roms` + `/roms2` | sur une R36S, vrai menu |
| Knulli | RG40XXV, RG35XX, TrimUI Smart Pro | Tools | les deux cartes `SHARE` | sur une RG40XXV, vrai menu |
| Batocera | PC, Raspberry Pi, consoles portables | Ports | `/userdata` + autres disques | vrai menu |
| ROCKNIX, AmberELEC, JELOS, EmuELEC, UnofficialOS | RG353, RGB30, Retroid Pocket 5 | Ports | jeux internes + externes | carte simulée |
| muOS | RG35XX, RG40XX, TrimUI Brick | Applications | SD1 + SD2 | carte simulée |
| MinUI, NextUI | TrimUI Brick / Smart Pro, Miyoo, RG35XX | Tools | la carte | carte simulée |
| TrimUI stock OS, CrossMix-OS | TrimUI Smart Pro, Brick | Apps | la carte | carte simulée |
| Onion, spruceOS | Miyoo Mini, Miyoo A30 | Apps | la carte | carte simulée |
| Recalbox, RetroPie, Lakka | Raspberry Pi, PC | SSH: `sh dotcleaner.sh --console` | `share` / `roms` | carte simulée |
| Steam Deck avec EmuDeck ou RetroDECK | Steam Deck | l'appli Linux, ou le shell | la carte SD (`Emulation/roms`) | carte simulée |
| Consoles Android | Retroid, AYN Odin, RG556… | mettre la carte dans un ordinateur et utiliser l'appli | — | — |

- **Vrai menu** : testé avec le logiciel de menu du firmware (EmulationStation) qui lance le launcher.
- **Carte simulée** : testé avec de vraies partitions montées là où ce firmware les monte, le launcher lancé depuis son vrai dossier.
- Seules la R36S et la RG40XXV ont été essayées sur du vrai matériel pour l'instant.

Votre console n'est pas dans la liste, ou ça ne marche pas ? [Dites-le-nous](https://github.com/Shadowix84/Dotcleaner-Multi-Software/issues/new?template=device_not_found.yml) avec votre `dotcleaner.log`.

[English](README.md) · [README principal](../../README.fr.md)
