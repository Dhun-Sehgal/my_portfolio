import { useEffect, useRef, useState } from "react";
import { AnimatePresence, m } from "motion/react";

const ROW = { happy: 0, curious: 1, confused: 2, surprised: 3, excited: 4, sleepy: 5, relaxed: 6 };
const SPRITE = { w: 28, h: 30 };
const pick = (list) => list?.[Math.floor(Math.random() * list.length)];

/** Text and controls the alien must keep clear of. */
const BUSY = "a, button, p, h1, h2, h3, h4, li, dt, dd, input, nav, [data-busy]";

/** 0 = open sky, 1 = completely on top of something people need to read or press. */
function crowding(x, y, w, h) {
  let hits = 0, seen = 0;
  for (const fx of [0.1, 0.5, 0.9]) for (const fy of [0.1, 0.5, 0.9]) {
    const px = x + w * fx, py = y + h * fy;
    // A card's button stretches over the whole card; count it only where it is drawn.
    const el = document.elementsFromPoint(px, py).find((e) => {
      if (!e.matches("[data-stretch]")) return true;
      const r = e.getBoundingClientRect();
      return px > r.left && px < r.right && py > r.top && py < r.bottom;
    });
    seen++;
    if (!el) hits += 1;
    else if (el.closest(BUSY)) hits += 1;
    else if (el.closest(".frame, .frame-flat")) hits += 0.12;
  }
  return hits / seen;
}

/**
 * The companion. Position is written straight to the DOM once per frame, so
 * following the cursor never re-renders React.
 */
export default function Alien({ t }) {
  const box = useRef(null);
  const sprite = useRef(null);
  const [bubble, setBubble] = useState(null);

  useEffect(() => {
    const still = matchMedia("(prefers-reduced-motion: reduce)").matches;
    const roams = !matchMedia("(hover: hover) and (pointer: fine)").matches;
    const scale = roams ? 2 : 2.5;
    const W = SPRITE.w * scale, H = SPRITE.h * scale;
    sprite.current.style.transform = `scale(${scale})`;
    box.current.style.width = `${W}px`;
    box.current.style.height = `${H}px`;

    const home = () => ({ x: innerWidth - W - 16, y: innerHeight - H - 16 });
    let pos = still || roams ? home() : { x: innerWidth * 0.52, y: innerHeight * 0.3 };
    let target = { ...pos };
    let vel = { x: 0, y: 0 };
    let cursor = null, speed = 0, lastMove = performance.now(), lastActive = lastMove;
    let mood = null, moodUntil = 0, hovering = false, wasSleepy = false;
    let nextBlink = lastMove + 2500, nextPlan = 0, nextFade = 0, nextTalk = lastMove + 2200, greeted = false;
    let flips = 0, lastDir = 0, lastScroll = scrollY, lastFlip = 0;
    let raf = 0, before = lastMove, bubbleTimer = 0, shown = "";

    const feel = (name, ms) => { mood = name; moodUntil = performance.now() + ms; };
    const say = (key, force) => {
      const now = performance.now();
      if (!t["alien.speech"] || (!force && now < nextTalk)) return;
      const line = pick(t[key]);
      if (!line) return;
      nextTalk = now + 22000; // at most one bubble every 22 seconds
      setBubble({ line, left: pos.x > innerWidth / 2 });
      clearTimeout(bubbleTimer);
      bubbleTimer = setTimeout(() => setBubble(null), 2600);
    };
    const wake = () => { lastActive = performance.now(); };

    const onMove = (e) => {
      if (e.pointerType === "touch") return;
      const now = performance.now();
      if (cursor) speed = speed * 0.7 + (Math.hypot(e.clientX - cursor.x, e.clientY - cursor.y) / Math.max(8, now - lastMove)) * 0.3;
      cursor = { x: e.clientX, y: e.clientY };
      lastMove = now;
      wake();
      if (speed > 3.6 && mood !== "surprised") feel("surprised", 900);
      const near = !!e.target.closest?.("[data-project]");
      if (near && !hovering) say("alien.projects");
      hovering = near;
    };
    const onDown = (e) => { wake(); if (e.target.closest?.("a, button")) feel("excited", 1100); };
    const onScroll = () => {
      wake();
      const d = Math.sign(scrollY - lastScroll), now = performance.now();
      lastScroll = scrollY;
      if (d && d !== lastDir) { flips = now - lastFlip < 700 ? flips + 1 : 0; lastFlip = now; lastDir = d; }
      if (flips >= 4) { flips = 0; feel("confused", 2200); say("alien.lost"); }
      nextPlan = Math.min(nextPlan, now + 120);
    };
    const onNews = (e) => { if (e.detail === "section" && mood !== "confused") { feel("happy", 1600); say("alien.section"); } };

    /** Choose the clearest spot around the cursor (or, on touch screens, near its own path). */
    const plan = (now) => {
      if (still) { target = home(); return; }
      const spots = [];
      if (roams || !cursor) {
        const s = now / 1000;
        const cx = innerWidth * (0.5 + 0.38 * Math.sin(s * 0.21)), cy = innerHeight * (0.5 + 0.3 * Math.sin(s * 0.13 + 1));
        for (const dx of [0, -110, 110]) for (const dy of [0, -120, 120, -240, 240]) spots.push([cx + dx, cy + dy, 0]);
        spots.push([innerWidth - W * 0.55, cy, 0.25]); // nothing free: peek in from the edge
      } else {
        const cx = cursor.x - W / 2, cy = cursor.y - H / 2;
        for (const [r, cost] of [[88, 0], [140, 0.06], [210, 0.14]])
          for (let a = 0; a < 8; a++) spots.push([cx + r * Math.cos((a * Math.PI) / 4 + 0.6), cy + r * Math.sin((a * Math.PI) / 4 + 0.6), cost]);
      }
      let best = null;
      for (const [x0, y0, cost] of spots) {
        const edge = roams && cost === 0.25;
        const x = edge ? x0 : Math.min(innerWidth - W - 8, Math.max(8, x0)), y = Math.min(innerHeight - H - 8, Math.max(68, y0));
        if (cursor && !roams && Math.hypot(x + W / 2 - cursor.x, y + H / 2 - cursor.y) < 62) continue;
        const travel = Math.hypot(x - pos.x, y - pos.y) / 2600; // prefer staying on the same side
        const score = crowding(x, y, W, H) + cost + travel;
        if (!best || score < best.score) best = { x, y, score };
      }
      if (best) target = best;
    };

    const tick = (now) => {
      raf = requestAnimationFrame(tick);
      const dt = Math.min(0.05, (now - before) / 1000);
      before = now;
      if (now - lastMove > 80) speed *= 0.9;
      if (now > nextPlan) {
        plan(now);
        nextPlan = now + (roams ? 1600 : 180);
      }
      if (now > nextFade) {
        nextFade = now + 250;
        const c = crowding(pos.x, pos.y, W, H);
        box.current.style.opacity = c > 0.45 ? 0.25 : c > 0.2 ? 0.55 : 1;
      }
      // Critically damped spring with a speed limit: never snaps, never overshoots.
      const k = roams ? 1.1 : 2.6;
      for (const a of ["x", "y"]) vel[a] += (k * k * (target[a] - pos[a]) - 2 * k * vel[a]) * dt;
      const v = Math.hypot(vel.x, vel.y), cap = roams ? 70 : 620;
      if (v > cap) { vel.x *= cap / v; vel.y *= cap / v; }
      pos.x += vel.x * dt; pos.y += vel.y * dt;
      const float = still ? 0 : Math.sin(now / 620) * 5;
      box.current.style.transform = `translate3d(${pos.x.toFixed(1)}px, ${(pos.y + float).toFixed(1)}px, 0)`;

      const idle = now - lastActive;
      const sleepy = idle > 16000;
      if (sleepy && !wasSleepy) say("alien.sleepy", true);
      wasSleepy = sleepy;
      if (!greeted && now > nextTalk) { greeted = true; feel("happy", 3000); say("alien.hello", true); }
      const face = now < moodUntil ? mood : sleepy ? "sleepy" : hovering ? "curious" : idle > 3500 ? "relaxed" : "happy";

      if (now > nextBlink + 140) nextBlink = now + 2400 + Math.random() * 3600;
      const blink = now > nextBlink ? 1 : 0;
      const dx = cursor ? cursor.x - pos.x - W / 2 : vel.x * 4, dy = cursor ? cursor.y - pos.y - H * 0.45 : vel.y * 4;
      const look = (dx > 34 ? 2 : dx < -34 ? 0 : 1) + (dy > 30 ? 6 : dy < -30 ? 0 : 3);
      const frame = `${-look * SPRITE.w}px ${-(ROW[face] * 2 + blink) * SPRITE.h}px`;
      if (frame !== shown) { sprite.current.style.backgroundPosition = shown = frame; box.current.dataset.face = face; }
    };

    addEventListener("pointermove", onMove, { passive: true });
    addEventListener("pointerdown", onDown, { passive: true });
    addEventListener("scroll", onScroll, { passive: true });
    addEventListener("keydown", wake);
    addEventListener("alien", onNews);
    raf = requestAnimationFrame(tick);
    return () => {
      cancelAnimationFrame(raf); clearTimeout(bubbleTimer);
      removeEventListener("pointermove", onMove); removeEventListener("pointerdown", onDown);
      removeEventListener("scroll", onScroll); removeEventListener("keydown", wake); removeEventListener("alien", onNews);
    };
  }, [t]);

  return (
    <div ref={box} className="alien" aria-hidden="true">
      <div ref={sprite} className="alien-sprite" />
      <AnimatePresence>
        {bubble && (
          <m.div initial={{ opacity: 0, y: 6 }} animate={{ opacity: 1, y: 0 }} exit={{ opacity: 0 }} transition={{ duration: 0.18, ease: (v) => Math.ceil(v * 4) / 4 }}
            className={`frame-flat absolute bottom-full mb-1 w-max bg-paper px-3 pb-1.5 pt-1 font-pixel text-xl leading-tight text-ink ${bubble.left ? "right-2" : "left-2"}`}>
            {bubble.line}
          </m.div>
        )}
      </AnimatePresence>
    </div>
  );
}
