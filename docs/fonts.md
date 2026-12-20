# Fonts

Every font or glyph sheet the build reads ends up inside the released patch, so its licence must allow that. One row
per file; a font with no known licence doesn't go into a release.

| File | Source (URL, version) | Licence | Redistributable in a patch | Used for | Changes made |
|---|---|---|---|---|---|
| `tools/font_en.py` | Drawn for this project (original 8×16 proportional bitmap font) | MIT (same as repo) | yes | All in-game English VWF text (installed into unused rows `0xD1..0xD4` of `/Font_DOM.nbfc`) | — |
