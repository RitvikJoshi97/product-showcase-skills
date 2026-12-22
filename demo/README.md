# Demo assets

Everything in the top-level README was made with the skills in this repo, using `site/` as the product.

| Output | Skill | Source in `showcase/` |
|---|---|---|
| `clip.gif`, `clip.mp4` | `feature-showcase-script`, `product-clips` | `skills-page-script.md`, `record.mjs`, `framing.json` |
| `hero.png` | `rotato-screenshots` | `capture-laptop.json`, `capture-phone.json` |
| `app-store-panels.jpg` | `app-store-screenshots` | `panels.json` |

To remake them, serve the page (`python3 -m http.server 4173 -d demo/site`) and ask Claude Code to regenerate the
demo assets with these skills. `panels.json` also needs an icon, the phone mockups and the Playfair Display fonts
(OFL, from github.com/google/fonts) beside it.
