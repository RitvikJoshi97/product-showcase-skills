# Web delivery

## Budgets (per asset, transferred)

| Asset | Target | Hard limit |
|---|---|---|
| Hero still (WebP at the width shown) | ≤ 150 KB | 300 KB |
| Feature still | ≤ 100 KB | 200 KB |
| Hero loop (MP4, 1080–1440p, 8–12 s) | ≤ 2 MB | 4 MB |
| Feature loop (3–6 s) | ≤ 800 KB | 1.5 MB |
| Play-once feature clip (15–35 s, 1280 px) | ≤ 1 MB | 1.5 MB |
| README PNG (transparent, ~1800 px) | ≤ 600 KB | 1 MB |

Over budget? Shorten the clip, lower `--crf` quality (raise the number), reduce
`--video-width`, or cut the frame rate to 30 for slow motion. For stills, use a smaller
largest size or a lower `--quality`.

## Markup patterns

`web_assets.py` writes `snippets.html`. Adapt it, don't paste blindly:

- **Hero:** `loading="eager" fetchpriority="high"` (pass `--hero`); everything else lazy.
- **Sizes attribute:** set `sizes` to how wide the image is actually displayed
  (e.g. `(min-width: 1024px) 50vw, 100vw` in a two-column feature row).
- **Intrinsic width/height** are always set, which prevents layout shift.
- **Transparent mockups** sit on the page background. Check them on both light and
  dark sections, and on GitHub's light and dark themes for READMEs.
- **Light/dark pairs:** use `<picture>` with `media="(prefers-color-scheme: dark)"`
  sources when the page follows the system theme; on GitHub use `#gh-dark-mode-only`
  / `#gh-light-mode-only` URL fragments.

### Video loops

```html
<video autoplay muted loop playsinline preload="metadata"
       poster="/showcase/hero-loop-poster.webp" width="1920" height="1080"
       aria-label="Dragging an invoice into Sent">
  <source src="/showcase/hero-loop.webm" type="video/webm">
  <source src="/showcase/hero-loop.mp4" type="video/mp4">
</video>
```

- `muted` + `playsinline` are required for autoplay (iOS).
- **Reduced motion:** don't autoplay for users who ask for less motion:
  ```css
  @media (prefers-reduced-motion: reduce) { video[autoplay] { display: none; } .video-fallback { display: block; } }
  ```
  or remove `autoplay` in JS when `matchMedia('(prefers-reduced-motion: reduce)').matches`,
  and show the poster or a still instead.
- Offer a pause control for loops longer than 5 s (WCAG 2.2.2).
- Lazy-load below-the-fold videos: `preload="none"` plus an IntersectionObserver that
  calls `play()` when visible.

### Play-once clips

```html
<video class="clip" muted playsinline preload="metadata" data-play-once width="1280" height="720"
       poster="clip-poster.webp" aria-label="…what happens in the clip…"><source src="clip.mp4" type="video/mp4"></video>
```
plus about 10 lines of JS: an IntersectionObserver at 0.5 that calls `play()` once, skipped under
`prefers-reduced-motion`. **Several clips on one page play one at a time** (owner: two playing at once "is not
great"): keep a queue; a clip starts only when nothing else is playing, and its `ended` event starts the next
clip that's in view and hasn't played.

**Controls and fallbacks for play-once clips** (owner request; React template:
`product-clips/templates/ShowcaseClip.tsx`):
- a small round button in the clip's bottom-right corner: play, pause, replay. Starting a clip pauses any other;
  after a visitor pauses one, clips stop starting by themselves. `aria-label` says which clip it controls;
- start clips in page order (let visibility settle ~60 ms, then sort by DOM position), not in observer order;
- **the clip in view gets to play**: one that scrolls out of view mid-play pauses (and carries on when it's back), or
  a strict queue makes a second row wait for the whole first row (~80 s with five clips);
- **slow or data-saving connections** (`navigator.connection.saveData`, or `effectiveType` 2g/3g): show a light
  picture with the play button, and render no `<video>` at all until it's pressed. Use **the clip's own poster**
  (same set, same background, matches the clip); a card's older picture looked tempting but was off-style, showed
  other data and, once, a real name and a recording status bar. Decide before rendering the `<video>`, or the
  browser has already started fetching it; until then render the card colour, not the poster (no double download);
- **a clip that fails** says so on the card ("Couldn't load the clip") and the button offers to try again;
- **a clip that fails** (an `error` on the `<source>` element, which is where a failed source reports, or not
  playing 6 s after it should) switches every unplayed clip to its picture;
- reduced motion: the last frame as a still, with the play button;
- **load only what's about to be seen** (a page of six clips was 6.4 MB on a full scroll): `preload="none"` and no
  `poster` attribute until a clip is within ~400 px of the viewport, then set the poster and `preload="metadata"`;
  the video itself downloads when it starts playing. `preload="auto"` there downloaded whole clips visitors scrolled
  past;
- **phones get a smaller rendition**: a 720 px encode of each clip (`-vf scale=720:-2`, CRF 30) as a first
  `<source media="(max-width: 767px)">`, the 1280 px file second. Half the bytes (4.8 → 2.6 MB for six clips) and
  indistinguishable at phone size; a 960 px encode saved only 5–20% (text detail, not pixels, costs the bits).
  Listen for `error` on the **last** `<source>`: that one failing means none could load.
  Test with a server that supports **byte ranges** (`Range:` → 206). Python's
`http.server` doesn't: Safari then won't play MP4 at all, and seeking restarts the video.

Budget for a 15–25 s UI clip at 1280 px: H.264 `-crf 28 -preset veryslow -tune animation` kept text crisp at about
450–990 KB; a 36 s two-phone clip needed `--crf 33` for 1.26 MB, still crisp. Close-ups cost more bits than wide shots, because more detail is moving.

**GitHub READMEs don't play an MP4 committed to the repo inline.** Either drag the MP4 into the README editor on
github.com (it becomes a `user-attachments` URL that plays inline, up to 10 MB), or commit a GIF. GIFs are large:
an 800 px, 15 fps GIF of a 12 s UI clip was 2.7 MB, and of a 17 s one 6 MB (the MP4s were 0.37 and 0.73 MB).

**Responsive images on a static export** (Next.js `output: "export"` can't resize at request time): pre-make
480/960/1280 px versions of the big pictures and set `images: { loader: "custom", loaderFile }` with a loader that maps
a requested width to the smallest version that covers it and returns any other image unchanged (for example a
`src/lib/image-loader.ts` with an `image-variants.json`). Give every `fill` image a real `sizes`. A phone at 3× needs
~1,170 px for a full-width picture, so without a ~1,280 px version it still takes the original.

### Frameworks

- **Next.js:** `<Image src="/showcase/hero-1920.webp" width={1920} height={…} alt="…" priority sizes="…" />`
  for the hero (Next makes its own sizes; the PNG fallback isn't needed). Use plain
  `<video>` for loops.
- **Astro:** `<Picture src={hero} formats={['avif','webp']} widths={[640,1280,1920]} alt="…" />`
  from the full-size PNG.
- **Plain HTML / static sites:** use `snippets.html` as written.

## Alt text

Describe what the image shows and why it's there, in one sentence: "An
invoice list with a template dialog open, shown on a MacBook." Don't start with "image of". Decorative duplicates get `alt=""`.

## Open Graph / social image

1200×630 PNG or JPG ≤ 300 KB: the hero mockup on the brand background with the
product name, made with `mockup.py --background "#hex" --aspect 1200:630` plus a text
overlay (Rotato `text.add`) or a design tool. Check it in a link-preview debugger.
