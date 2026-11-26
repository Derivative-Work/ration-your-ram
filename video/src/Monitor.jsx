import {Img, staticFile} from 'remotion';
import cutouts from './data/monitor_cutouts.json';
import {TYPE} from './theme.js';

// The cabinet monitor: a generated still (FLUX.2 [dev], the user's pick, cut out by scripts/cutouts.py) with a real
// screen composited onto its blank screen through the screen's own mask (production log 69). The screen shows either
// a real terminal's text, typeset from its terminal.cast, or `children` (a capture of a real page). Every word on it
// is Remotion's or the capture's; nothing on a screen is re-created.
export const CabinetMonitor = ({asset, text, height = 790, cols = 0, children}) => {
  const c = cutouts[asset];
  const k = height / c.height, w = c.width * k, b = c.screen;
  const mask = `url(${staticFile(`gen/${asset}_screen_alpha.png`)})`;
  return (
    <div style={{position: 'relative', width: w, height}}>
      <Img src={staticFile(`gen/${asset}_cabinet.png`)} style={{position: 'absolute', inset: 0, width: w, height}} />
      <div style={{position: 'absolute', inset: 0, WebkitMaskImage: mask, maskImage: mask, WebkitMaskSize: '100% 100%',
        maskSize: '100% 100%'}}>
        <div style={{position: 'absolute', inset: 0, background: '#0b0e0b'}} />
        {children
          ? <div style={{position: 'absolute', left: b.x * k, top: b.y * k, width: b.w * k, height: b.h * k, overflow: 'hidden'}}>
              {children}</div>
          : <pre style={{position: 'absolute', left: (b.x + b.w * 0.07) * k, top: (b.y + b.h * 0.08) * k, width: b.w * 0.86 * k,
              height: b.h * 0.84 * k, overflow: 'hidden', margin: 0, fontFamily: TYPE,
              // cols: fit that many monospace columns across the screen (Courier's advance is 0.6 em); else S05's size
              fontSize: cols ? (b.w * 0.86 * k) / (cols * 0.6) : Math.round(b.w * k / 34),
              lineHeight: 1.3, color: '#dcf3d6', whiteSpace: 'pre-wrap', wordBreak: 'break-all',
              textShadow: '0 0 6px rgba(200,255,200,0.5)', display: 'flex', flexDirection: 'column', justifyContent: 'flex-end'}}>{text}</pre>}
        <div style={{position: 'absolute', inset: 0,
          background: 'repeating-linear-gradient(0deg, rgba(0,0,0,0.22) 0px, rgba(0,0,0,0.22) 2px, transparent 2px, transparent 4px)'}} />
        <div style={{position: 'absolute', left: b.x * k, top: b.y * k, width: b.w * k, height: b.h * k,
          background: 'radial-gradient(ellipse at center, transparent 50%, rgba(0,0,0,0.65) 100%)'}} />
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
