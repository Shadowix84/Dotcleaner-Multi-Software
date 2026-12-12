# Dotcleaner — RG40XXV, RG35XX et autres consoles Knulli (aussi Batocera)

Supprimez les fichiers `._*` et `.DS_Store` que macOS laisse sur votre carte SD, **depuis la console**, sans ordinateur. Vos jeux, sauvegardes et BIOS ne sont jamais touchés.

## 1. Télécharger

Téléchargez [**Dotcleaner-console.zip**](https://github.com/Shadowix84/Dotcleaner-Multi-Software/releases/latest/download/Dotcleaner-console.zip) et décompressez-le sur votre ordinateur.

## 2. Copier sur la carte SD

- Copier : `Dotcleaner.sh` et le dossier `icons`
- Vers : `roms/tools/` (sur Batocera : `roms/ports/`), sur la carte nommée **SHARE**

## 3. Mettre à jour la liste des jeux

Dans le menu de la console, mettez à jour la liste des jeux pour que Dotcleaner apparaisse.

## 4. Le lancer

Sur la console, ouvrez **Tools → Dotcleaner** (sur Batocera : **Ports**).

## Ce que vous voyez

Il n'y a **pas d'écran** sur Knulli : c'est normal. Le nettoyage prend quelques secondes, puis vous revenez au menu. Ouvrez `dotcleaner.log` (dans `roms/tools/` sur la carte `SHARE`) pour voir ce qui a été supprimé.

## En cas de problème

- Rien n'apparaît dans le menu : vérifiez le dossier, puis mettez à jour la liste des jeux.
- Les fichiers `._` sont revenus : macOS les recrée à chaque copie de fichiers sur la carte depuis un Mac. Relancez Dotcleaner après.
- Toujours bloqué ? [Dites-le-nous](https://github.com/Shadowix84/Dotcleaner-Multi-Software/issues/new?template=device_not_found.yml) avec votre `dotcleaner.log`.


[← Tous les appareils](README.fr.md) · [English](rg40xxv-knulli.md)
