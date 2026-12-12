# Dotcleaner — R36S and other ArkOS consoles (R36S, RG351, RG353, dArkOS)

Remove the `._*` and `.DS_Store` files that macOS leaves on your SD card, **from the console itself**, without a computer. Your games, saves and BIOS are never touched.

## 1. Download

Download [**Dotcleaner-console.zip**](https://github.com/Shadowix84/Dotcleaner-Multi-Software/releases/latest/download/Dotcleaner-console.zip) and unzip it on your computer.

## 2. Copy to the SD card

- Copy: `Dotcleaner.sh` and the `icons` folder
- To: `ports/` on the card named **EASYROMS**

## 3. Start it

On the console, open **Ports → Dotcleaner**.

## What you see

A very simple text screen shows each step, then the console goes back to the menu after 6 seconds. If the console has a second SD card, it is cleaned too.

## If something goes wrong

- Nothing appears in the menu: check the folder, then update the game lists.
- The `._` files came back: macOS recreates them each time you copy files to the card from a Mac. Run Dotcleaner again afterwards.
- Still stuck? [Tell us](https://github.com/Shadowix84/Dotcleaner-Multi-Software/issues/new?template=device_not_found.yml) with your `dotcleaner.log`.


[← All devices](README.md) · [Français](r36s-arkos.fr.md)
