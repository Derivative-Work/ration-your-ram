import {Img, random, staticFile, useCurrentFrame} from 'remotion';
import cutouts from './data/monitor_cutouts.json';
import {TYPE} from './theme.js';

// The worn screen's text: a ghost a little to the right, then the text.
const Screen = ({text, pre, tw, th}) => (<>
  <pre style={{...pre, left: tw * 0.012, top: 0, width: tw, height: th, opacity: 0.26, filter: 'blur(0.6px)'}}>{text}</pre>
  <pre style={{...pre, left: 0, top: 0, width: tw, height: th}}>{text}</pre>
</>);

// The cabinet monitor: a generated still (FLUX.2 [dev], the user's picks: one per box, timeline.cabinets; cut out by
// scripts/cutouts.py) with a real screen composited onto its blank screen through the screen's own mask (log 69).
// The screen shows either a real terminal's text, typeset from its terminal.cast, or `children` (a capture of a real
// page). Every word on it is Remotion's or the capture's; nothing on a screen is re-created.
//
// `worn`: the old box's screen (S10, S18b; user, Nov 27, "modify the CRT effect on the older one to have more CRT
// artifacts"), so it can't be taken for the new box's. Over the same text: a ghost (a faint echo to the right, as from a
// reflected signal), a horizontal hold that slips (a few rows torn sideways at a time), a hum bar rolling down the
// screen, flicker, snow, heavier scanlines, more bloom and a darker edge. Each frame's artifacts come from the frame
// number (seeded), so every render repeats. The text itself is the same.
const HUM_FRAMES = 70;     // the hum bar's roll: once down the screen every 70 frames (2.9 s)
export const CabinetMonitor = ({asset, text, height = 790, cols = 0, children, worn = false}) => {
  const frame = useCurrentFrame();
  const c = cutouts[asset];
  const k = height / c.height, w = c.width * k, b = c.screen;
  const mask = `url(${staticFile(`gen/${asset}_screen_alpha.png`)})`;
  const id = `worn-${asset}`, tick = Math.floor(frame / 2);            // the tears and the snow change 12 times a second
  const tx = (b.x + b.w * 0.07) * k, ty = (b.y + b.h * 0.08) * k, tw = b.w * 0.86 * k, th = b.h * 0.84 * k;
  const pre = {position: 'absolute', margin: 0, fontFamily: TYPE, overflow: 'hidden',
    // cols: fit that many monospace columns across the screen (Courier's advance is 0.6 em); else S05's size
    fontSize: cols ? tw / (cols * 0.6) : Math.round(b.w * k / 34),
    lineHeight: 1.3, color: '#dcf3d6', whiteSpace: 'pre-wrap', wordBreak: 'break-all',
    textShadow: worn ? '0 0 9px rgba(200,255,200,0.7)' : '0 0 6px rgba(200,255,200,0.5)',
    display: 'flex', flexDirection: 'column', justifyContent: 'flex-end'};
  const hum = (frame % HUM_FRAMES) / HUM_FRAMES;
  const lh = pre.fontSize * 1.3, rows = Math.max(1, Math.floor(th / lh));
  const tears = !worn ? [] : [0, 1, 2].filter((i) => random(`tear-${tick}-${i}`) < 0.45).map((i) => ({
    row: Math.floor(random(`tear-row-${tick}-${i}`) * rows), n: 1 + Math.floor(random(`tear-n-${tick}-${i}`) * 2),
    dx: (random(`tear-dx-${tick}-${i}`) - 0.5) * lh * 0.9}));
  return (
    <div style={{position: 'relative', width: w, height}}>
      <Img src={staticFile(`gen/${asset}_cabinet.png`)} style={{position: 'absolute', inset: 0, width: w, height}} />
      <div style={{position: 'absolute', inset: 0, WebkitMaskImage: mask, maskImage: mask, WebkitMaskSize: '100% 100%',
        maskSize: '100% 100%'}}>
        <div style={{position: 'absolute', inset: 0, background: '#0b0e0b'}} />
        {children
          ? <div style={{position: 'absolute', left: b.x * k, top: b.y * k, width: b.w * k, height: b.h * k, overflow: 'hidden'}}>
              {children}</div>
          : !worn
            ? <pre style={{...pre, left: tx, top: ty, width: tw, height: th}}>{text}</pre>
            : <>
                <svg width={0} height={0} style={{position: 'absolute'}}>
                  <filter id={`${id}-snow`} x="0" y="0" width="100%" height="100%">
                    <feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves="2" seed={tick + 101} />
                    <feColorMatrix type="saturate" values="0" />
                  </filter>
                </svg>
                <div style={{position: 'absolute', left: tx, top: ty, width: tw, height: th, overflow: 'hidden',
                  transform: `translateX(${((random(`jit-${tick}`) - 0.5) * 0.8).toFixed(2)}px)`}}>
                  <Screen text={text} pre={pre} tw={tw} th={th} />
                  {/* the hold slipping: a few whole rows (on the text's own line grid, counted from the bottom, where
                      the text sits) torn sideways for a tick, over the steady rows */}
                  {tears.map((r, i) => (
                    <div key={i} style={{position: 'absolute', left: 0, top: th - (r.row + r.n) * lh, width: tw, height: r.n * lh,
                      overflow: 'hidden', background: '#0b0e0b'}}>
                      <div style={{position: 'absolute', left: r.dx, top: -(th - (r.row + r.n) * lh), width: tw, height: th}}>
                        <Screen text={text} pre={pre} tw={tw} th={th} /></div>
                    </div>))}
                </div>
              </>}
        {worn && <>
          <svg style={{position: 'absolute', left: b.x * k, top: b.y * k, width: b.w * k, height: b.h * k, opacity: 0.13,
            mixBlendMode: 'screen'}}><rect width="100%" height="100%" filter={`url(#${id}-snow)`} /></svg>
          <div style={{position: 'absolute', left: b.x * k, width: b.w * k, top: (b.y + (hum * 1.5 - 0.35) * b.h) * k, height: 0.35 * b.h * k,
            background: 'linear-gradient(180deg, transparent 0%, rgba(255,255,255,0.07) 35%, rgba(0,0,0,0.2) 70%, transparent 100%)'}} />
          <div style={{position: 'absolute', inset: 0, background: `rgba(0,0,0,${(0.14 * random(`flicker-${frame}`)).toFixed(3)})`}} />
        </>}
        <div style={{position: 'absolute', inset: 0,
          background: `repeating-linear-gradient(0deg, rgba(0,0,0,${worn ? 0.36 : 0.22}) 0px, rgba(0,0,0,${worn ? 0.36 : 0.22}) 2px, transparent 2px, transparent 4px)`}} />
        <div style={{position: 'absolute', left: b.x * k, top: b.y * k, width: b.w * k, height: b.h * k,
          background: worn ? 'radial-gradient(ellipse at center, transparent 38%, rgba(0,0,0,0.88) 100%)'
            : 'radial-gradient(ellipse at center, transparent 50%, rgba(0,0,0,0.65) 100%)'}} />
        <div style={{position: 'absolute', left: b.x * k, top: b.y * k, width: b.w * k, height: b.h * k,
          background: 'linear-gradient(125deg, rgba(255,255,255,0.14) 0%, transparent 36%)'}} />
      </div>
    </div>
  );
};

// A recording's text up to `t` seconds, with carriage returns honoured as a terminal would (a line rewritten in place
// shows its last version), trimmed to the last `rows` lines.
export const castAt = (rec, t, rows = 22) => {
  let s = '';
  for (const e of rec.events) { if (e.t > t) break; s += e.text; }
  return s.replace(/\r\n/g, '\n').split('\n').map((l) => l.split('\r').pop()).slice(-rows).join('\n');
};
