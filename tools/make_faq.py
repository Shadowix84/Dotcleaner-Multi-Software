#!/usr/bin/env python3
"""Builds the question pages of the website (site/faq/*.html), sitemap.xml and robots.txt.

    python3 tools/make_faq.py

One page per question people type into a search engine, in English and French.
Edit PAGES below, run the script, commit the result.
"""
import html
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = os.path.join(ROOT, "site")
BASE = "https://shadowix84.github.io/Dotcleaner-Multi-Software/"
RELEASES = "https://github.com/Shadowix84/Dotcleaner-Multi-Software/releases/latest"

UI = {
    "en": {"home": "Dotcleaner", "cta": "Remove them in one click", "ctad": "Dotcleaner is free and open source. It deletes only the macOS junk files, never your games, saves or BIOS.",
           "btn": "Download Dotcleaner", "more": "Other questions", "console": "Step-by-step guides for your console", "lang": "Français"},
    "fr": {"home": "Dotcleaner", "cta": "Les supprimer en un clic", "ctad": "Dotcleaner est gratuit et open source. Il ne supprime que les fichiers inutiles de macOS, jamais vos jeux, sauvegardes ou BIOS.",
           "btn": "Télécharger Dotcleaner", "more": "Autres questions", "console": "Guides pas à pas pour votre console", "lang": "English"},
}

PAGES = [
    {
        "slug": "dot-underscore-files",
        "en": {
            "q": "What are the ._ files on my SD card, and can I delete them?",
            "d": "The ._ files are hidden copies that macOS adds when you copy files to an SD card or USB drive. They are safe to delete.",
            "a": [
                "When you copy a file from a Mac to a drive formatted as FAT32 or exFAT (most SD cards and USB drives), macOS cannot store the file's extra information (tags, Finder data) inside the drive. It writes it in a second, hidden file with the same name and a <b>._</b> in front: <b>._Pokemon.gba</b> next to <b>Pokemon.gba</b>.",
                "These files are only useful to a Mac. They do nothing on a console or a Windows PC, so <b>deleting them is safe</b>. Your games are the files without the <b>._</b>.",
                "macOS recreates them each time you copy new files from a Mac, so cleaning once is not always enough: clean again after each copy.",
                "macOS also has a built-in command, <code>dot_clean</code>, that merges these files into the real ones. Dotcleaner simply deletes them, and also removes the other macOS leftovers (.DS_Store, .Spotlight-V100, .Trashes...) in one go.",
            ],
        },
        "fr": {
            "q": "Que sont les fichiers ._ sur ma carte SD, et puis-je les supprimer ?",
            "d": "Les fichiers ._ sont des copies cachées que macOS ajoute quand vous copiez des fichiers sur une carte SD ou une clé USB. On peut les supprimer sans risque.",
            "a": [
                "Quand vous copiez un fichier depuis un Mac vers un disque formaté en FAT32 ou exFAT (la plupart des cartes SD et des clés USB), macOS ne peut pas ranger les informations supplémentaires du fichier (étiquettes, données du Finder) dans le disque. Il les écrit dans un deuxième fichier caché, au même nom précédé de <b>._</b> : <b>._Pokemon.gba</b> à côté de <b>Pokemon.gba</b>.",
                "Ces fichiers ne servent qu'à un Mac. Ils ne font rien sur une console ou un PC Windows, donc <b>les supprimer ne risque rien</b>. Vos jeux sont les fichiers sans le <b>._</b>.",
                "macOS les recrée à chaque copie de nouveaux fichiers depuis un Mac : un seul nettoyage ne suffit pas toujours, nettoyez de nouveau après chaque copie.",
                "macOS a aussi une commande intégrée, <code>dot_clean</code>, qui fusionne ces fichiers avec les vrais. Dotcleaner les supprime simplement, et retire en même temps les autres restes de macOS (.DS_Store, .Spotlight-V100, .Trashes...).",
            ],
        },
    },
    {
        "slug": "games-appear-twice",
        "en": {
            "q": "Why do my games appear twice, or as broken games, on my handheld?",
            "d": "Duplicate or broken games on a retro handheld usually come from ._ files that macOS left next to your ROMs.",
            "a": [
                "If a game shows up twice, or a second copy with a strange name and no picture that will not start, look for <b>._</b> files. A console menu lists files by name and does not know that <b>._Golden Sun.gba</b> is only a Mac leftover: it shows it like a real game.",
                "The fix is to delete the files that start with <b>._</b>. You can do it from your Mac (Dotcleaner), or from the console itself with the console launcher, without a computer.",
                "After cleaning, update the game list in your console menu so the ghost entries disappear.",
                "If you still see duplicates after that, the cause is something else, for example the same game stored in two folders or in two formats.",
            ],
        },
        "fr": {
            "q": "Pourquoi mes jeux apparaissent en double, ou cassés, sur ma console portable ?",
            "d": "Des jeux en double ou cassés sur une console portable viennent le plus souvent de fichiers ._ laissés par macOS à côté de vos ROM.",
            "a": [
                "Si un jeu apparaît deux fois, ou qu'une deuxième copie au nom étrange, sans image, refuse de démarrer, cherchez les fichiers <b>._</b>. Le menu d'une console liste les fichiers par leur nom et ne sait pas que <b>._Golden Sun.gba</b> n'est qu'un reste de Mac : il l'affiche comme un vrai jeu.",
                "La solution est de supprimer les fichiers qui commencent par <b>._</b>. Vous pouvez le faire depuis votre Mac (Dotcleaner), ou depuis la console elle-même avec le lanceur console, sans ordinateur.",
                "Après le nettoyage, mettez à jour la liste des jeux dans le menu de la console pour que les entrées fantômes disparaissent.",
                "Si vous voyez encore des doublons ensuite, la cause est autre, par exemple le même jeu rangé dans deux dossiers ou en deux formats.",
            ],
        },
    },
    {
        "slug": "ds-store-files",
        "en": {
            "q": "What is .DS_Store, and is it safe to delete?",
            "d": ".DS_Store is a hidden file where the macOS Finder remembers how a folder is displayed. It is safe to delete.",
            "a": [
                "<b>.DS_Store</b> is created by the Finder in each folder you open. It remembers things like icon positions and the window size. Nothing else uses it.",
                "<b>Deleting it is safe.</b> The worst that can happen is that the Finder forgets how that folder was displayed.",
                "On an SD card used in a console, these files are just clutter, and some menus show them. macOS creates them again when you browse the card, so they come back.",
                "The same goes for the hidden folders <b>.Spotlight-V100</b> (search index), <b>.Trashes</b> (the drive's Trash) and <b>.fseventsd</b> (change log): macOS rebuilds them when needed.",
            ],
        },
        "fr": {
            "q": "Qu'est-ce que .DS_Store, et peut-on le supprimer sans risque ?",
            "d": ".DS_Store est un fichier caché où le Finder de macOS retient l'affichage d'un dossier. On peut le supprimer sans risque.",
            "a": [
                "<b>.DS_Store</b> est créé par le Finder dans chaque dossier que vous ouvrez. Il retient des choses comme la position des icônes et la taille de la fenêtre. Rien d'autre ne l'utilise.",
                "<b>Le supprimer ne risque rien.</b> Au pire, le Finder oublie comment ce dossier était affiché.",
                "Sur une carte SD utilisée dans une console, ces fichiers ne font qu'encombrer, et certains menus les affichent. macOS les recrée quand vous parcourez la carte, ils reviennent donc.",
                "Il en va de même pour les dossiers cachés <b>.Spotlight-V100</b> (index de recherche), <b>.Trashes</b> (la corbeille du disque) et <b>.fseventsd</b> (journal des changements) : macOS les reconstruit au besoin.",
            ],
        },
    },
    {
        "slug": "clean-sd-card-on-console",
        "en": {
            "q": "Can I clean my SD card from the console itself, without a computer?",
            "d": "Yes: a small launcher copied to the card removes the macOS junk from the console menu. It works on ArkOS, Knulli, muOS, Onion, MinUI and more.",
            "a": [
                "Yes. Dotcleaner has a console launcher: you copy one file to the card, then start it from the console menu. It finds the game card (or both cards, if you have two) and removes the macOS leftovers.",
                "It works on ArkOS and dArkOS (R36S and similar), Knulli and Batocera (RG40XXV, RG35XX...), muOS, Onion, spruceOS, MinUI, NextUI, TrimUI and others. Each console has its own folder for it: see the step-by-step guides.",
                "Your games, saves and BIOS are never touched. A <b>dotcleaner.log</b> file next to the launcher tells you what was deleted. On Knulli no screen is shown while it runs: that is normal.",
            ],
        },
        "fr": {
            "q": "Puis-je nettoyer ma carte SD depuis la console elle-même, sans ordinateur ?",
            "d": "Oui : un petit lanceur copié sur la carte retire les fichiers inutiles de macOS depuis le menu de la console. Il fonctionne sur ArkOS, Knulli, muOS, Onion, MinUI et d'autres.",
            "a": [
                "Oui. Dotcleaner a un lanceur console : vous copiez un fichier sur la carte, puis vous le lancez depuis le menu de la console. Il trouve la carte des jeux (ou les deux cartes, si vous en avez deux) et retire les restes de macOS.",
                "Il fonctionne sur ArkOS et dArkOS (R36S et semblables), Knulli et Batocera (RG40XXV, RG35XX...), muOS, Onion, spruceOS, MinUI, NextUI, TrimUI et d'autres. Chaque console a son dossier : voyez les guides pas à pas.",
                "Vos jeux, sauvegardes et BIOS ne sont jamais touchés. Un fichier <b>dotcleaner.log</b> à côté du lanceur indique ce qui a été supprimé. Sur Knulli, aucun écran ne s'affiche pendant l'exécution : c'est normal.",
            ],
        },
    },
    {
        "slug": "security-warning",
        "en": {
            "q": "Why does my computer warn me when I open Dotcleaner for the first time?",
            "d": "Dotcleaner is free and not signed with a paid certificate, so macOS and Windows ask once before opening it. Here is how to open it, and how to check the file.",
            "a": [
                "macOS and Windows warn about any program that is not signed with a paid developer certificate (about 99 USD a year for Apple). Dotcleaner is free and open source, so it is not signed that way. The warning appears once, at the first launch.",
                "<b>On a Mac:</b> try to open Dotcleaner, then go to <b>System Settings → Privacy &amp; Security</b>, scroll down and click <b>Open Anyway</b>. On older versions of macOS you can also right-click the app and choose <b>Open</b>.",
                "<b>On Windows:</b> when you see <i>Windows protected your PC</i>, click <b>More info</b>, then <b>Run anyway</b>.",
                "<b>To be sure the file is the real one:</b> download it only from the official <a href=\"https://github.com/Shadowix84/Dotcleaner-Multi-Software/releases/latest\">releases page</a>, and compare its checksum with <code>SHA256SUMS.txt</code> from the same page (on a Mac: <code>shasum -a 256 Dotcleaner-macOS.dmg</code>; on Windows: <code>Get-FileHash Dotcleaner-Windows.exe</code>). The whole source code is public and every release is built automatically on GitHub.",
            ],
        },
        "fr": {
            "q": "Pourquoi mon ordinateur m'avertit-il quand j'ouvre Dotcleaner pour la première fois ?",
            "d": "Dotcleaner est gratuit et n'est pas signé avec un certificat payant : macOS et Windows demandent une fois avant de l'ouvrir. Voici comment l'ouvrir et comment vérifier le fichier.",
            "a": [
                "macOS et Windows avertissent pour tout programme qui n'est pas signé avec un certificat de développeur payant (environ 99 dollars par an chez Apple). Dotcleaner est gratuit et open source, il n'est donc pas signé ainsi. L'avertissement n'apparaît qu'une fois, au premier lancement.",
                "<b>Sur Mac :</b> essayez d'ouvrir Dotcleaner, puis allez dans <b>Réglages Système → Confidentialité et sécurité</b>, descendez et cliquez sur <b>Ouvrir quand même</b>. Sur les anciennes versions de macOS, vous pouvez aussi faire un clic droit sur l'app et choisir <b>Ouvrir</b>.",
                "<b>Sur Windows :</b> quand vous voyez <i>Windows a protégé votre ordinateur</i>, cliquez sur <b>Informations complémentaires</b>, puis sur <b>Exécuter quand même</b>.",
                "<b>Pour être sûr que le fichier est le bon :</b> téléchargez-le uniquement depuis la <a href=\"https://github.com/Shadowix84/Dotcleaner-Multi-Software/releases/latest\">page officielle des versions</a>, et comparez son empreinte avec <code>SHA256SUMS.txt</code> de la même page (sur Mac : <code>shasum -a 256 Dotcleaner-macOS.dmg</code> ; sur Windows : <code>Get-FileHash Dotcleaner-Windows.exe</code>). Tout le code source est public et chaque version est construite automatiquement sur GitHub.",
            ],
        },
    },
]

CSS = """body{font:17px/1.6 -apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,sans-serif;margin:0;color:#1b2430;background:#fff}
main{max-width:720px;margin:0 auto;padding:28px 20px 60px}header a{color:#2a62c4;text-decoration:none;font-weight:600}
nav{display:flex;justify-content:space-between;margin-bottom:28px}h1{font-size:1.9rem;line-height:1.25}
code{background:#eef2f8;padding:1px 6px;border-radius:5px}.cta{margin:34px 0;padding:22px;border-radius:16px;background:#eef4ff}
.cta h2{margin:0 0 6px;font-size:1.2rem}.btn{display:inline-block;margin-top:8px;padding:10px 18px;border-radius:12px;background:#2a62c4;color:#fff;text-decoration:none;font-weight:600}
ul{padding-left:20px}a{color:#2a62c4}@media(prefers-color-scheme:dark){body{background:#0f141b;color:#e6edf3}a,header a{color:#6ea2ff}.btn{color:#fff}code{background:#1e2733}.cta{background:#17233a}}"""


def fname(slug, lang):
    return slug + ("-fr" if lang == "fr" else "") + ".html"


def render(page, lang):
    p, u = page[lang], UI[lang]
    other = "fr" if lang == "en" else "en"
    url = BASE + "faq/" + fname(page["slug"], lang)
    items = "".join("<li><a href=\"%s\">%s</a></li>" % (fname(o["slug"], lang), html.escape(o[lang]["q"]))
                    for o in PAGES if o is not page)
    guides = "../#consoles" if lang == "en" else "../#consoles"
    body = "".join("<p>%s</p>" % t for t in p["a"])
    return f"""<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(p["q"])} - Dotcleaner</title>
<meta name="description" content="{html.escape(p["d"])}">
<link rel="canonical" href="{url}">
<link rel="alternate" hreflang="{lang}" href="{url}">
<link rel="alternate" hreflang="{other}" href="{BASE}faq/{fname(page["slug"], other)}">
<link rel="icon" href="../icon-256.png">
<style>{CSS}</style>
</head>
<body>
<main>
<header><nav><a href="../">{u["home"]}</a><a href="{fname(page["slug"], other)}">{u["lang"]}</a></nav></header>
<h1>{html.escape(p["q"])}</h1>
{body}
<div class="cta"><h2>{u["cta"]}</h2><p>{u["ctad"]}</p><a class="btn" href="{RELEASES}">{u["btn"]}</a></div>
<p><a href="{guides}">{u["console"]}</a></p>
<h2>{u["more"]}</h2>
<ul>{items}</ul>
</main>
</body>
</html>
"""


def main():
    out = os.path.join(SITE, "faq")
    os.makedirs(out, exist_ok=True)
    urls = [BASE]
    for page in PAGES:
        for lang in ("en", "fr"):
            with open(os.path.join(out, fname(page["slug"], lang)), "w", encoding="utf-8") as f:
                f.write(render(page, lang))
            urls.append(BASE + "faq/" + fname(page["slug"], lang))
    with open(os.path.join(SITE, "sitemap.xml"), "w", encoding="utf-8") as f:
        f.write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n')
        f.writelines("  <url><loc>%s</loc></url>\n" % u for u in urls)
        f.write("</urlset>\n")
    with open(os.path.join(SITE, "robots.txt"), "w", encoding="utf-8") as f:
        f.write("User-agent: *\nAllow: /\nSitemap: %ssitemap.xml\n" % BASE)
    print("wrote", len(urls) - 1, "pages")


if __name__ == "__main__":
    main()
