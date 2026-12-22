# Shot list: <product> — <destination>

**Thesis:** <Audience> sees that <product> <benefit> by seeing <moment>.
**Destination(s):** <README hero / landing hero / feature section …>
**Look:** <device colour, background (transparent / #hex), light/dark, canvas ratio>
**Demo data:** <path to seed script or fixture; capture date it assumes>

| id | role | device (screen px) | theme | app state to set up | focal subject | framing | capture |
|---|---|---|---|---|---|---|---|
| hero | hero | MacBook Pro M3 14-inch (3024×1964) | light | Invoice list, 10 rows, 1 overdue | the list | wide | capture_web.mjs `list-light` |
| templates | proof | same | dark | New invoice dialog, 5 templates | the selected template | wide | `templates-dark` |
| details | proof | same | light | Invoice "Northwind, March" open, 2 notes | the dialog | wide | `details` |

## Motion (video only)

| t (s) | beat | camera / device | screen | text overlay | eye on |
|---|---|---|---|---|---|
| 0.0–2.5 | open | wide, yaw −12° | list | — | list |
| 2.5–5.5 | reveal | push to the templates, yaw → 0° (Out Sine) | — | "Start from a template" | the templates |
| 5.5–8.0 | resolve | pull back to opening pose | — | — | list |

## Checks
- [ ] Captured at the device's exact pixel size
- [ ] No real or private data; status bar clean (phones)
- [ ] Poster test: each still / first and last frame works on its own
- [ ] Light and dark variants match (same state, same camera)
