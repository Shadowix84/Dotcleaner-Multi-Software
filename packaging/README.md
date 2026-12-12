# Package-manager files

Ready-to-publish files, **not published yet** (each needs its own repository under your account):

| File | Where it goes | Install command once published |
| --- | --- | --- |
| `dotcleaner.rb` | repository `Shadowix84/homebrew-dotcleaner`, folder `Casks/` | `brew install --cask shadowix84/dotcleaner/dotcleaner` |
| `dotcleaner.json` | repository `Shadowix84/scoop-dotcleaner`, folder `bucket/` | `scoop bucket add dotcleaner https://github.com/Shadowix84/scoop-dotcleaner` then `scoop install dotcleaner` |

Version and checksums are those of the latest release (from `SHA256SUMS.txt`). The Scoop file updates
itself (`checkver` / `autoupdate`); for the cask, change `version` and `sha256` after each release.
