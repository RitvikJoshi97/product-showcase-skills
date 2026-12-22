# Showcase script format

Copy this into `showcase/<feature>-script.md` and fill every field.

```markdown
# <Feature> — showcase script

**Thesis:** <Audience> understands that <feature> <benefit> when they see <moment>.
**Headline:** <≤ 6 words>
**Support line:** <≤ 14 words>
**Shape:** Moment | Before → after | Do it | Tour   **Length:** <s>   **Loop:** yes/no
**Destination:** <landing hero / feature section / README / social>, <aspect ratio>
**Device:** <exact Rotato device name> (<screen px>)   **Theme:** light | dark

## Beats

| # | time (s) | beat | screen (state + action) | camera / device | on-screen text (placement) | eye on |
|---|---|---|---|---|---|---|
| 1 | 0.0–2.0 | <name> | <state>; <action or "static"> | <plain words> | "<copy>" (<where>) | <one subject> |
| 2 | … | | | | | |

Loop point / ending: <how the last frame leads back to the first, or the poster frame>.
Voice-over (optional): <one line per beat, or "none">.

## Capture plan

| capture | type | size | setup | steps |
|---|---|---|---|---|
| hero.png | still | 3024×1964 | demo data set A, light, cursor hidden | open board X |
| flow.mp4 | recording | 3024×1964 | as above, drawn pointer / tap rings | 1.9 s on the start screen, then 1. … 2. … (short pauses after each step) |

**Demo data:** <seed script path or a description: entities, names, dates relative to today>.

## Claims check
- <each claim on screen or in copy> — true in <version/commit>: yes
```

## Writing tips

- Name beats by what the viewer learns ("pain", "one click", "payoff"), not by
  what the camera does.
- Captions: sentence case, no trailing full stop on single phrases, numbers as digits.
- Keep interface words exactly as in the UI (case, punctuation, ellipses).
- When a beat depends on timing inside a recording, note the recording timestamp:
  `flow.mov @ 3.2 s — card lands in Applied`.
