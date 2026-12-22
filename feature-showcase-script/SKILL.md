---
name: feature-showcase-script
description: Write the script for showcasing a product feature in a short video or animated section — the story beats, on-screen text, what the screen shows at each moment, timing, and the exact app states and demo data to capture. Use when asked to "write a script/storyboard for a feature video", "how should we show off X", "plan a launch clip", or before recording a demo. Produces a beat sheet that shot-director and rotato-screenshots can execute. No voice-over by default (web loops are muted).
---

# Feature showcase script

A showcase script is a production document. It says what the viewer should
understand, which few moments prove it, and exactly what to capture and when. It isn't
marketing prose. The output is `showcase/<feature>-script.md` in the format of
`references/script-format.md`; a worked example is in `references/example.md`.

## 1. Understand the feature from the source

Read the code, README, changelog or PR before writing a word. Note:

- What problem it solves, and for whom: the before state and the pain.
- The **one moment** where the value is visible: the "aha" state on screen.
- The steps to get there in the real UI: clicks, keys, data needed.
- Anything that isn't true or isn't shipped yet. Never script a capability the
  product doesn't have, and never fake UI.

## 2. Write the message

- **Thesis (one sentence):** "*[Audience] understands that [feature] [benefit] when
  they see [moment].*"
- **Headline:** ≤ 6 words, concrete, benefit first ("Columns that fit your work",
  not "Introducing configurable columns").
- **Support line:** ≤ 14 words, says how.
- Use the product's own vocabulary; match UI labels exactly.

## 3. Choose the shape

Pick the shortest structure that proves the thesis:

| Shape | Length | Beats | Use for |
|---|---|---|---|
| **Moment** | 3–6 s still or loop | show the result in context, then a subtle reveal | a feature card on a landing page |
| **Before → after** | 6–10 s | pain state → one action → better state | features that remove friction |
| **Do it** | 15–25 s, plays once | start → 1–3 real steps → payoff | interactions (drag, shortcut, command): the usual shape for a recorded clip (`product-clips`) |
| **Two people** | 25–35 s, plays once | sender acts → hand-off → receiver sees and accepts it | sharing, inviting, approving: two phones side by side |
| **Tour** | 15–30 s | 3–4 moments, each with a caption | a launch or "what's new" clip |

Rules:

- **2–4 beats.** Each beat adds new information, has one focal subject, and has a
  reason to follow the previous one. If two beats are interchangeable, cut one.
- **Show, don't caption everything.** At most one short caption per beat, and
  captions that name the benefit, not the click.
- **Reading time:** caption hold ≥ `max(2 s, words ÷ 3 + 0.5 s)`. Interactions
  happen at human speed with small pauses; a demo recorded too fast reads as a glitch.
- **End on the payoff,** a settled, legible frame that also works as the poster.
  Clips play once by default; only a loop needs a last frame that flows back into the first.
- **No sound needed.** Websites autoplay muted. If voice-over is requested, write it
  as a separate column and keep the visuals self-explanatory anyway.

## 4. Specify production details

For every beat, fill in the following (see the format):

- **Time range** and **beat name**.
- **Screen:** the exact app state and the action happening, if any.
- **Camera / device:** in plain words (wide, push in to the totals, turn
  slightly left). `shot-director` turns this into Rotato operations.
- **On-screen text:** exact copy, and where it sits relative to its subject.
- **Eye on:** the single focal subject.

Then list the **capture plan**:

- Stills or recordings, at the device's pixel size, in order.
- Demo data: what must exist (names, dates relative to today, counts). Prefer a seed
  script so it can be regenerated.
- Setup per capture: theme, window or viewport, dialogs open, status bar override. Stills hide
  the cursor; recordings show a drawn pointer (desktop) or tap rings (touch).

## 5. Check before handing off

- [ ] Every claim is true of the shipped product.
- [ ] The thesis is visible without the captions.
- [ ] 2–4 beats, each with one focal subject; no checklist touring.
- [ ] Copy fits: headline ≤ 6 words, caption lines ≤ ~40 characters.
- [ ] Timing adds up; reading holds are long enough; the loop point is defined.
- [ ] The capture plan is reproducible by someone who hasn't seen the app.

Hand the script to `shot-director` (devices, framing, motion) and the orchestrator
(`showcase-orchestrator`) for production.
