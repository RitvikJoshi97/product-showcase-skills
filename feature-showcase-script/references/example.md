# Example: invoice templates (a made-up invoicing app) — showcase script

**Thesis:** Freelancers understand that an invoice takes seconds when they see a template fill in every line.
**Headline:** Invoices that fill themselves in
**Support line:** Pick a template, choose a client, send.
**Shape:** Do it   **Length:** 17 s   **Loop:** no (plays once, ends on the payoff)
**Destination:** landing page feature section, 4:3
**Device:** MacBook Pro M3 14-inch (3024×1964)   **Theme:** dark

## Beats

| # | time (s) | beat | screen (state + action) | camera / device | on-screen text (placement) | eye on |
|---|---|---|---|---|---|---|
| 1 | 0.0–2.5 | the start | Invoice list: a few sent, a few paid | wide, slight left yaw | — | the list |
| 2 | 2.5–4.0 | one choice | New invoice dialog, "Monthly retainer" template selected | push in on the templates (Out Sine, 1 s) | "Start from a template" (right of the templates) | the selected template |
| 3 | 4.0–7.5 | payoff | The invoice, lines and total filled in | pull back to wide while yaw returns to 0° (one move) | "Filled in for you" (above the device) | the total |
| 4 | 7.5–17 | send it | Send clicked; the invoice appears under Sent | close on the new row, held to the end | — | the new row |

Ending: held on the new row at the same zoom; no zoom out, no loop. (Camera from `follow_plan.py`.)
Voice-over: none.

## Capture plan

The screen changes three times, and a Rotato plan can't swap stills mid-clip, so the
screen is one **recording**. Stills are for the poster and the static fallback.

| capture | type | size | setup | steps |
|---|---|---|---|---|
| flow.mp4 | recording | 1008×655 CSS at 3× (3024×1964) | demo set, dark, drawn pointer | 1.9 s on the list → New invoice → "Monthly retainer" → client → Create → Send → hold 2.6 s |
| sent-dark.png | still | 3024×1964 | as above | the final state (poster and fallback) |

**Demo data:** `showcase/seed.py`. 10 invoices (one overdue, one due today) for fictional
clients (Northwind, Contoso, Fabrikam…), two templates.

## Claims check
- "Start from a template" — templates exist in the New invoice dialog: yes
- "Filled in for you" — a template sets the lines and total: yes
