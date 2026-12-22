"use client";

// A product clip on the landing page.
// - Plays once when it's half in view, one clip at a time: when a clip ends, the next one in view that hasn't
//   played starts. It then rests on its last frame. A clip that scrolls out of view mid-play pauses (and carries on
//   when it's back), so the clip the visitor is looking at always gets to play.
// - A small button in the bottom-right corner plays, pauses or replays it. Starting a clip pauses any other; once
//   a visitor pauses a clip, clips stop starting by themselves.
// - Nothing downloads until a clip nears the viewport: then its poster and the video's metadata load; the video
//   itself downloads when it starts playing. Screens up to 767 px wide get a 720 px rendition (`srcSmall`).
// - On a slow or data-saving connection the card shows its picture (`fallback`) and the video is only downloaded if
//   the visitor presses play. If a clip fails to load, or hasn't started 6 s after it should have, every clip that
//   hasn't played yet quietly switches to its picture (the connection or a blocker is probably the problem); play
//   still works on each. "Couldn't load the clip" only shows on a clip the visitor pressed play on.
// - Visitors who ask for less motion see the clip's last frame (`still`), with a play button.
import Image from "next/image";
import { useEffect, useRef, useState } from "react";
import { Pause, Play, RotateCcw } from "lucide-react";

type Status = "idle" | "playing" | "paused" | "ended";
type Mode = "pending" | "video" | "fallback" | "reduced";
type Entry = { el: HTMLVideoElement; visible: boolean; played: boolean };

const clips: Entry[] = [];
let current: Entry | null = null;
let visitorPaused = false;
let networkFailed = false; // one clip couldn't load: the rest show their pictures
let scheduled: ReturnType<typeof setTimeout> | undefined;
const FAILED = "showcase-clip-network-failed";

function start(e: Entry) {
  if (current && current !== e && !current.el.paused) current.el.pause();
  current = e;
  e.played = true;
  if (e.el.ended) e.el.currentTime = 0;
  e.el.play().catch(() => {
    if (current === e) current = null;
  });
}

function playNext() {
  // Wait for every clip's visibility to settle, then take them in page order.
  clearTimeout(scheduled);
  scheduled = setTimeout(() => {
    if (visitorPaused || networkFailed) return;
    if (current && !current.el.paused && !current.el.ended) return;
    const next = clips
      .filter((c) => c.visible && !c.played)
      .sort((a, b) => (a.el.compareDocumentPosition(b.el) & Node.DOCUMENT_POSITION_FOLLOWING ? -1 : 1))[0];
    if (next) start(next);
  }, 60);
}

function slowConnection() {
  const c = (navigator as Navigator & { connection?: { saveData?: boolean; effectiveType?: string } }).connection;
  return !!c && (!!c.saveData || ["slow-2g", "2g", "3g"].includes(c.effectiveType ?? ""));
}

export function ShowcaseClip({
  src,
  srcSmall,
  poster,
  still,
  fallback,
  label,
  name,
}: {
  src: string;
  srcSmall?: string; // a smaller rendition for phones
  poster: string;
  still: string;
  fallback: string;
  label: string;
  name: string; // short, for the button: "Play clip: New board"
}) {
  const ref = useRef<HTMLVideoElement>(null);
  const entryRef = useRef<Entry | null>(null);
  const wantPlay = useRef(false); // the visitor pressed play on the picture: start as soon as the video exists
  const [mode, setMode] = useState<Mode>("pending"); // no <video> until we know it should load
  const [status, setStatus] = useState<Status>("idle");
  const [failed, setFailed] = useState(false); // the clip couldn't load (shown on the card)

  useEffect(() => {
    if (window.matchMedia("(prefers-reduced-motion: reduce)").matches) setMode("reduced");
    else if (slowConnection() || networkFailed) setMode("fallback");
    else setMode("video");
    const onFailed = () => setMode((m) => (m === "video" && !entryRef.current?.played ? "fallback" : m));
    window.addEventListener(FAILED, onFailed);
    return () => window.removeEventListener(FAILED, onFailed);
  }, []);

  useEffect(() => {
    if (mode !== "video") return;
    const v = ref.current;
    if (!v) return;
    const entry: Entry = { el: v, visible: false, played: false };
    entryRef.current = entry;
    clips.push(entry);
    let stall: ReturnType<typeof setTimeout> | undefined;
    const release = () => {
      if (current === entry) current = null;
    };
    const giveUp = () => {
      v.pause();
      release();
      setMode("fallback");
      if (wantPlay.current) setFailed(true); // the visitor asked for this clip: say it didn't load
      else {
        networkFailed = true;
        window.dispatchEvent(new Event(FAILED));
      }
    };
    const onPlay = () => {
      setStatus("playing");
      clearTimeout(stall);
      if (!wantPlay.current && v.readyState < 3) stall = setTimeout(() => v.readyState < 3 && giveUp(), 6000);
    };
    const onPlaying = () => clearTimeout(stall);
    const onPause = () => {
      clearTimeout(stall);
      if (!v.ended) setStatus("paused");
    };
    const onEnded = () => {
      setStatus("ended");
      release();
      playNext();
    };
    const onError = () => giveUp();
    v.addEventListener("play", onPlay);
    v.addEventListener("playing", onPlaying);
    v.addEventListener("pause", onPause);
    v.addEventListener("ended", onEnded);
    v.addEventListener("error", onError);
    const sources = v.querySelectorAll("source");
    const source = sources[sources.length - 1]; // the last <source> failing means none could load
    source?.addEventListener("error", onError); // a failed <source> reports here, not on the video
    const io = new IntersectionObserver(
      ([e]) => {
        entry.visible = e.isIntersecting;
        if (!e.isIntersecting && current === entry && !v.paused && !v.ended) {
          // scrolled away mid-clip: pause it (it carries on from here when it's back in view) and let a clip
          // that is in view play instead
          entry.played = false;
          v.pause();
          setStatus("idle");
          current = null;
        }
        playNext();
      },
      { threshold: 0.5 },
    );
    io.observe(v);
    const near = new IntersectionObserver(
      ([e]) => {
        if (e.isIntersecting) {
          // shortly before the clip is in view: its poster and metadata; the video itself loads when it plays
          v.poster = poster; // a site with responsive images can pick a size here (for example through its image loader)
          v.preload = "metadata";
          near.disconnect();
        }
      },
      { rootMargin: "400px 0px" },
    );
    near.observe(v);
    if (wantPlay.current) start(entry);
    return () => {
      io.disconnect();
      near.disconnect();
      clearTimeout(stall);
      v.removeEventListener("play", onPlay);
      v.removeEventListener("playing", onPlaying);
      v.removeEventListener("pause", onPause);
      v.removeEventListener("ended", onEnded);
      v.removeEventListener("error", onError);
      source?.removeEventListener("error", onError);
      release();
      clips.splice(clips.indexOf(entry), 1);
      entryRef.current = null;
    };
  }, [mode, poster]);

  const press = () => {
    if (mode === "pending") return;
    if (mode !== "video") {
      setFailed(false);
      wantPlay.current = true;
      setMode("video");
      return;
    }
    const e = entryRef.current;
    if (!e) return;
    wantPlay.current = true;
    if (status === "playing") {
      visitorPaused = true;
      e.el.pause();
    } else {
      start(e);
    }
  };

  const action = failed ? "Try again" : mode !== "video" || status === "idle" || status === "paused" ? "Play" : status === "playing" ? "Pause" : "Replay";
  const Icon = action === "Pause" ? Pause : action === "Replay" || action === "Try again" ? RotateCcw : Play;

  return (
    <>
      {mode === "video" ? (
        <video
          ref={ref}
          className="absolute inset-0 h-full w-full object-cover"
          muted
          playsInline
          preload="none"
          aria-label={label}
          width={1280}
          height={960}
        >
          {srcSmall && <source src={srcSmall} type="video/mp4" media="(max-width: 767px)" />}
          <source src={src} type="video/mp4" />
        </video>
      ) : mode === "pending" ? (
        <div className="absolute inset-0 bg-neutral-100" aria-hidden="true" />
      ) : (
        <Image
          src={mode === "reduced" ? still : fallback}
          alt={label}
          fill
          sizes="(min-width: 1024px) 58vw, 100vw"
          className="object-cover"
        />
      )}
      {failed && (
        <p className="absolute bottom-3 left-3 z-10 rounded-full bg-white/90 px-3 py-1 text-xs text-muted-foreground shadow-sm ring-1 ring-black/5" role="status">
          Couldn&apos;t load the clip
        </p>
      )}
      <button
        type="button"
        onClick={(ev) => {
          ev.stopPropagation();
          press();
        }}
        aria-label={failed ? `Try loading the clip again: ${name}` : `${action} clip: ${name}`}
        title={`${action} clip`}
        className="absolute bottom-2.5 right-2.5 z-10 grid h-8 w-8 place-items-center rounded-full bg-white/85 text-foreground shadow-sm ring-1 ring-black/5 backdrop-blur transition-colors hover:bg-white focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-primary"
      >
        <Icon size={14} strokeWidth={2.25} className={action === "Play" ? "translate-x-[1px]" : undefined} />
      </button>
    </>
  );
}
