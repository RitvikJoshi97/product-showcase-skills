# Product showcase skills

AI coding tools and their design skills can now build a website or app that looks right for its job. The pictures on it
are still the hard part. A landing page needs to show the product: screenshots inside real devices, clips of it being
used, images for the store. Those still take real work, and it's easy to end up with placeholders or flat screenshots.

These Claude Code skills do that work. Point them at your product and they plan the shots, capture your real screens,
and make device mockups, short clips of real taps and typing, and App Store screenshots. The pictures on this page were
made with them, about this repo ([how](demo/)).

![A skill being picked on a MacBook, with the camera following each step](demo/clip.gif)

## Where these fit

| Step | Good tools for it |
|---|---|
| Build the site or app | [`frontend-design`](https://github.com/anthropics/skills/tree/main/skills/frontend-design), Anthropic's skill for interfaces that don't look templated |
| Get the pictures of it | The skills in this repo |
| Make a longer video | [HyperFrames](https://github.com/heygen-com/hyperframes), HeyGen's open-source HTML-to-video framework with agent skills: titles, captions, music and launch videos |

The clips from `product-clips` are ordinary MP4s, so you can use them as footage in a HyperFrames video.

## What you get

**Device mockups** from screenshots captured at each device's exact size:

![The same page on a MacBook and an iPhone](demo/hero.png)

**App Store panels**, composed and sliced from one config file:

![Three store screenshots with headlines and tilted phones](demo/app-store-panels.jpg)

## The skills

| Skill | Use it to… |
|---|---|
| `showcase-orchestrator` | Run the whole thing: brief → script → shots → capture → render → web assets → review |
| `feature-showcase-script` | Write the story for one feature: beats, captions, timing, capture plan |
| `shot-director` | Choose devices, screens and framing, plan motion, specify captures |
| `rotato-screenshots` | Capture at device size and render mockup stills, tiles and multi-device heroes |
| `product-clips` | Record the product in use (web, desktop, iOS, two phones), cut it, frame each moment |
| `app-store-screenshots` | Headlines, backgrounds and tilted phones, sliced into store panels |

Ask for the end result ("make visuals for our landing page") and the orchestrator pulls in the others, or call one
directly ("write a script for showing off search", "put these screenshots on a MacBook").

## Install

With the [`skills`](https://github.com/vercel-labs/skills) CLI, which works with Claude Code, Codex, Cursor and others:

```bash
npx skills@latest add RitvikJoshi97/product-showcase-skills
```

With [APM](https://github.com/microsoft/apm), Microsoft's Agent Package Manager:

```bash
apm install RitvikJoshi97/product-showcase-skills --target claude
```

Install all six: they call each other's scripts by relative path, so one on its own may be missing what it needs.

To work on the skills themselves, clone the repo and link them, so edits reach every project:

```bash
git clone https://github.com/RitvikJoshi97/product-showcase-skills && cd product-showcase-skills
mkdir -p ~/.claude/skills
for s in */SKILL.md; do ln -sfn "$PWD/${s%/SKILL.md}" ~/.claude/skills/${s%/SKILL.md}; done
```

## Requirements

- macOS with [Rotato](https://rotato.app) (tested with 162.1); its command line tool is inside the app.
- Python 3 with Pillow, and ffmpeg.
- Playwright for web captures.
- Xcode simulators or Android `adb` for mobile captures.

## How these are developed

1. Use a skill on a real job.
2. Write down what went wrong and what the feedback was.
3. Fix the skill, keeping the lesson general: no project names, accounts or paths.
4. If its output changed, remake the demo in `demo/`.

Measured values (framings, timings, file sizes) come from the tool versions named beside them. Check them again after
an update.

## License

[MIT](LICENSE) © 2026 Ritvik Joshi
