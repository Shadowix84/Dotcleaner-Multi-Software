# Dotcleaner — RG35XX, RG40XX, TrimUI Brick and other muOS consoles

Remove the `._*` and `.DS_Store` files that macOS leaves on your SD card, **from the console itself**, without a computer. Your games, saves and BIOS are never touched.

## 1. Download

Download [**Dotcleaner-console.zip**](https://github.com/Shadowix84/Dotcleaner-Multi-Software/releases/latest/download/Dotcleaner-console.zip) and unzip it on your computer.

## 2. Copy to the SD card

- Copy: the `muOS/MUOS/application/Dotcleaner` folder from the zip
- To: `MUOS/application/` on the card named **ROMS**

## 3. Start it

On the console, open **Applications → Dotcleaner**.

## What you see

The launcher cleans both cards, then you are back in the menu. The result is in `dotcleaner.log` next to the launcher.

## If something goes wrong

- Nothing appears in the menu: check the folder, then update the game lists.
- The `._` files came back: macOS recreates them each time you copy files to the card from a Mac. Run Dotcleaner again afterwards.
- Still stuck? [Tell us](https://github.com/Shadowix84/Dotcleaner-Multi-Software/issues/new?template=device_not_found.yml) with your `dotcleaner.log`.


[← All devices](README.md) · [Français](rg35xx-muos.fr.md)
