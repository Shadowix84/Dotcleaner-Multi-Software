# Dotcleaner — RG40XXV, RG35XX and other Knulli consoles (also Batocera)

Remove the `._*` and `.DS_Store` files that macOS leaves on your SD card, **from the console itself**, without a computer. Your games, saves and BIOS are never touched.

## 1. Download

Download [**Dotcleaner-console.zip**](https://github.com/Shadowix84/Dotcleaner-Multi-Software/releases/latest/download/Dotcleaner-console.zip) and unzip it on your computer.

## 2. Copy to the SD card

- Copy: `Dotcleaner.sh` and the `icons` folder
- To: `roms/tools/` (on Batocera: `roms/ports/`) on the card named **SHARE**

## 3. Update the game lists

In the console menu, update the game lists so that Dotcleaner appears.

## 4. Start it

On the console, open **Tools → Dotcleaner** (on Batocera: **Ports**).

## What you see

There is **no screen** on Knulli: that is normal. The cleaning takes a few seconds, then you are back in the menu. Open `dotcleaner.log` (in `roms/tools/` on the `SHARE` card) to see what was deleted.

## If something goes wrong

- Nothing appears in the menu: check the folder, then update the game lists.
- The `._` files came back: macOS recreates them each time you copy files to the card from a Mac. Run Dotcleaner again afterwards.
- Still stuck? [Tell us](https://github.com/Shadowix84/Dotcleaner-Multi-Software/issues/new?template=device_not_found.yml) with your `dotcleaner.log`.


[← All devices](README.md) · [Français](rg40xxv-knulli.fr.md)
