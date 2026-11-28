import {AbsoluteFill, Audio, Easing, OffthreadVideo, Sequence, interpolate, random, staticFile, useCurrentFrame} from 'remotion';
import cast from './data/cast_take.json';
import castS18b from './data/cast_s18b.json';
import defaultCube from './data/default_cube.json';
import cutouts from './data/monitor_cutouts.json';
import {SCENES} from './scenes/Scenes.jsx';
import {useShow} from './Bare.jsx';
import {Newspaper} from './scenes/Scenes3.jsx';
import {CabinetMonitor} from './Monitor.jsx';
import {ShotDuration} from './shot.js';
import {Img} from 'remotion';
import {W} from './theme.js';
import {loadFont as loadOswald} from '@remotion/google-fonts/Oswald';
import {loadFont as loadCourier} from '@remotion/google-fonts/CourierPrime';

// The brief's visual system: the 4:3 picture is the whole frame, 1440 x 1080 (it was pillarboxed in 16:9 until Nov 27:
// "I want a 4:3 1080p video"; production log 144), inside a thin rounded gate; cream, black, ration-book buff and one red; a condensed poster sans for headlines and a typewriter face for data and captions.
const {fontFamily: HEAD} = loadOswald('normal', {weights: ['500', '700'], subsets: ['latin']});
const {fontFamily: TYPE} = loadCourier('normal', {weights: ['400', '700'], subsets: ['latin']});
const C = {cream: '#f3ead3', paper: '#fbf6e8', ink: '#1d1a14', buff: '#d8c39a', red: '#b3261e', muted: '#6b6250'};
const SOURCE = {G: 'Remotion graphic', S: 'screen capture', C: 'camera', V: 'generated video', R: 'Blender render', A: 'audio event'};

const tc = (s, fps) => {
  const f = Math.round(s * fps);
  const mm = Math.floor(f / (60 * fps)), ss = Math.floor(f / fps) % 60, ff = f % fps;
  return `${String(mm).padStart(2, '0')}:${String(ss).padStart(2, '0')}:${String(ff).padStart(2, '0')}`;
};

const Card = ({shot, fps}) => {
  const frame = useCurrentFrame();   // frames since this shot began
  const sources = shot.source.split('+').map((s) => s.trim()).filter(Boolean);
  const tech = shot.grade === 'technicolor';
  const mixAt = shot.mix_start == null ? null : shot.mix_start + frame / fps;
  return (
    <AbsoluteFill style={{background: tech ? '#f1dcc0' : C.paper, color: C.ink, padding: '64px 72px',
      filter: tech ? 'saturate(0.8) sepia(0.15)' : 'grayscale(1)'}}>
      <div style={{display: 'flex', alignItems: 'baseline', gap: 28}}>
        <div style={{fontFamily: HEAD, fontWeight: 700, fontSize: 150, lineHeight: 1}}>{shot.id === 'END' ? 'END CARD' : shot.id}</div>
        <div style={{display: 'flex', gap: 12, flexWrap: 'wrap'}}>
          {sources.map((s) => (
            <div key={s} style={{fontFamily: TYPE, fontWeight: 700, fontSize: 26, border: `3px solid ${C.ink}`, padding: '2px 12px'}}>
              {s} · {SOURCE[s] || s}</div>))}
        </div>
      </div>
      <div style={{fontFamily: TYPE, fontWeight: 700, fontSize: 44, marginTop: 26, lineHeight: 1.2}}>{shot.cue}</div>
      <div style={{fontFamily: TYPE, fontSize: shot.picture.length > 400 ? 26 : 31, marginTop: 24, lineHeight: 1.35, maxHeight: 470,
        overflow: 'hidden'}}>{shot.picture}</div>
      <div style={{position: 'absolute', left: 72, bottom: 190, fontFamily: TYPE, fontSize: 24, color: C.muted, lineHeight: 1.5}}>
        <div>{shot.segment.toUpperCase()} · {tech ? 'TECHNICOLOR' : 'BLACK-AND-WHITE'} · {(shot.end - shot.start).toFixed(2)} s</div>
        <div>master {tc(shot.start + frame / fps, fps)}{mixAt != null ? `   ·   mix ${mixAt.toFixed(2)} s` : ''}</div>
      </div>
      {(shot.inserts || shot.merged_from || shot.underlay) && (
        <div style={{marginTop: 22, fontFamily: TYPE, fontSize: 24, lineHeight: 1.35,
          borderTop: `2px dashed ${C.muted}`, paddingTop: 12}}>
          {shot.underlay && <div><b>UNDER IT · {shot.underlay.id} ({shot.underlay.source}):</b> {shot.underlay.picture}</div>}
          {(shot.inserts || []).map((x) => <div key={x.id}><b>INSERT · {x.id} ({x.source}):</b> {x.picture}</div>)}
          {(shot.merged_from || []).map((x) => <div key={x.id}><b>MERGED IN · {x.id} ({x.source}):</b> {x.picture}</div>)}
        </div>)}
      {shot.countdown && <Countdown shot={shot} fps={fps} />}
      {shot.placeholder && (
        <div style={{position: 'absolute', right: 72, bottom: 196, fontFamily: HEAD, fontWeight: 700, fontSize: 30,
          color: C.paper, background: C.ink, padding: '4px 14px', letterSpacing: '0.08em'}}>PLACEHOLDER LENGTH</div>)}
    </AbsoluteFill>
  );
};

// S03: a newsreel leader counting 5 to 1 on the fanfare's beats, then the title card. Under it plays S01: the probe
// band before the posters (user, Nov 27; a Blender render, scenes/blender/shots/s01.py), seen through the leader: a
// light scrim inside the circle and a sweep round it on each count keep the numbers readable, and the title sits on a
// dark band.
const Countdown = ({shot, fps}) => {
  const frame = useCurrentFrame();
  const s = frame / fps, {beat_s, title_at} = shot.countdown;
  const n = 5 - Math.floor(s / beat_s);
  const under = shot.underlay && shot.underlay.render;
  const sweep = ((s % beat_s) / beat_s) * 360;
  const ink = 'drop-shadow(0 0 10px rgba(0,0,0,0.85))';
  return (
    <AbsoluteFill style={{background: C.ink, color: C.cream, alignItems: 'center', justifyContent: 'center', filter: 'grayscale(1)'}}>
      {under && <RenderClip render={under} />}
      {s < title_at ? (<>
        {under && <div style={{position: 'absolute', width: 720, height: 720, borderRadius: '50%',
          background: `conic-gradient(rgba(0,0,0,0.38) ${sweep}deg, rgba(0,0,0,0.18) ${sweep}deg)`}} />}
        <div style={{position: 'absolute', width: 720, height: 720, borderRadius: '50%', border: `10px solid ${C.cream}`, filter: ink}} />
        <div style={{position: 'absolute', width: 2, height: 1080, background: C.cream, filter: ink}} />
        <div style={{position: 'absolute', width: W, height: 2, background: C.cream, filter: ink}} />
        <div style={{fontFamily: HEAD, fontWeight: 700, fontSize: 420, lineHeight: 1, filter: ink}}>{n}</div>
      </>) : (<div style={{position: 'relative', textAlign: 'center', padding: '34px 80px', background: under ? 'rgba(0,0,0,0.62)' : undefined}}>
        <div style={{fontFamily: HEAD, fontWeight: 700, fontSize: 150, letterSpacing: '0.04em'}}>RATION YOUR RAM</div>
        <div style={{fontFamily: TYPE, fontSize: 48, marginTop: 10}}>A Public Service Message</div>
      </div>)}
      <div style={{position: 'absolute', left: 72, bottom: 190, fontFamily: TYPE, fontSize: 22, color: C.buff,
        textShadow: '0 0 6px #000'}}>
        S03 over {shot.underlay.id}{under ? ` (rendered): ${under.note}` : `: ${shot.underlay.picture}`}</div>
    </AbsoluteFill>
  );
};

// S05 as a panel beside S06, outside the film layer: the real terminal of the run that made the take, replayed fast.
const castText = (upTo) => {
  let s = '';
  for (const e of cast.events) { if (e.t > upTo) break; s += e.text; }
  return s.replace(/\r\n?/g, '\n');
};
const Panel = ({shot, fps}) => {
  const frame = useCurrentFrame();
  const dur = shot.to_frame - shot.from_frame;
  const p = Math.min(1, frame / Math.max(1, dur - shot.panel.slide_out_frames));
  const lines = castText(p * cast.duration_s).split('\n').slice(-30);
  const out = interpolate(frame, [dur - shot.panel.slide_out_frames, dur], [0, -820], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  return (
    <div style={{position: 'absolute', left: 30 + out, top: 135, width: 750, height: 810, background: '#0d0c0a',
      border: `2px solid ${C.buff}`, borderRadius: 10, padding: 16, overflow: 'hidden'}}>
      <div style={{fontFamily: HEAD, fontSize: 22, color: C.buff, letterSpacing: '0.1em', marginBottom: 8}}>
        S05 · REAL TERMINAL · {cast.source.split('/').slice(1, 4).join('/')}</div>
      <pre style={{margin: 0, fontFamily: TYPE, fontSize: 15, lineHeight: 1.3, color: '#e9e2cf', whiteSpace: 'pre-wrap', wordBreak: 'break-all'}}>
        {lines.join('\n')}</pre>
    </div>
  );
};

// S05 inside the film: a period monitor drawn in code, graded with the picture (brief, Visual system: "OBS captures are
// shown inside a period monitor frame drawn in Remotion and graded with the rest, but never re-created"). The text on
// its screen is the run's real terminal output, typeset from terminal.cast.
const Monitor = ({text}) => (
  <div style={{width: 600, height: 790, position: 'relative', borderRadius: 30, padding: '38px 38px 0',
    background: 'linear-gradient(160deg, #6b5338 0%, #3f2f1f 55%, #2b2015 100%)',
    boxShadow: 'inset 0 0 0 6px #241a10, inset 0 2px 0 8px rgba(255,255,255,0.06), 0 22px 44px rgba(0,0,0,0.55)'}}>
    <div style={{background: '#16120d', borderRadius: 46, padding: 18, boxShadow: 'inset 0 0 22px #000'}}>
      <div style={{position: 'relative', height: 520, borderRadius: 64, overflow: 'hidden', background: '#0a0d0a'}}>
        <pre style={{margin: 0, padding: '30px 34px', fontFamily: TYPE, fontSize: 13, lineHeight: 1.32, color: '#d9f2d2',
          whiteSpace: 'pre-wrap', wordBreak: 'break-all', textShadow: '0 0 6px rgba(200,255,200,0.45)'}}>{text}</pre>
        <div style={{position: 'absolute', inset: 0,
          background: 'repeating-linear-gradient(0deg, rgba(0,0,0,0.28) 0px, rgba(0,0,0,0.28) 2px, transparent 2px, transparent 4px)'}} />
        <div style={{position: 'absolute', inset: 0, background: 'radial-gradient(ellipse at center, transparent 52%, rgba(0,0,0,0.7) 100%)'}} />
        <div style={{position: 'absolute', inset: 0, background: 'linear-gradient(125deg, rgba(255,255,255,0.10) 0%, transparent 38%)'}} />
      </div>
    </div>
    <div style={{display: 'flex', justifyContent: 'space-between', alignItems: 'center', padding: '30px 24px 0'}}>
      <div style={{width: 300, height: 120, borderRadius: 14, boxShadow: 'inset 0 0 0 4px #241a10',
        background: 'repeating-linear-gradient(90deg, #2a1f14 0px, #2a1f14 5px, #4a3824 5px, #4a3824 9px)'}} />
      <div style={{display: 'flex', gap: 26}}>
        {[0, 1].map((k) => (<div key={k} style={{width: 74, height: 74, borderRadius: '50%',
          background: 'radial-gradient(circle at 35% 30%, #e6cf9a, #8a6a34 60%, #3b2b14 100%)', boxShadow: '0 4px 8px rgba(0,0,0,0.6)'}} />))}
      </div>
    </div>
  </div>
);

// CabinetMonitor (S05's generated cabinet with a real screen composited in) lives in Monitor.jsx.

// The monitor beside the newsreel, inside the gate; it slides out over the shot's last frames as Verse 1 starts.
const splitAmount = (shot, frame) => {   // 1: the monitor is in and the picture docked right; 0: picture full frame
  const dur = shot.to_frame - shot.from_frame, n = shot.panel.slide_out_frames;
  return Math.min(interpolate(frame, [0, n], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'}),   // slides in
    interpolate(frame, [dur - n, dur], [1, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'}));          // slides out
};
const MonitorSplit = ({shot, fps, asset, children}) => {
  const frame = useCurrentFrame();
  const showLabels = useShow('labels');
  const dur = shot.to_frame - shot.from_frame, n = shot.panel.slide_out_frames;
  const p = Math.min(1, frame / Math.max(1, dur - n));
  const m = splitAmount(shot, frame);
  const text = castText(p * cast.duration_s).split('\n').slice(-24).join('\n');
  return (
    <AbsoluteFill>
      <div style={{position: 'absolute', inset: 0, transformOrigin: '100% 50%', transform: `scale(${1 - 0.42 * m})`}}>
        <Iris shot={shot} which="in">{children}</Iris></div>
      <div style={{position: 'absolute', left: 48 - 760 * (1 - m), top: 145, filter: 'grayscale(1) contrast(1.08)'}}>
        {asset ? <CabinetMonitor asset={asset} text={text} /> : <Monitor text={text} />}
        {showLabels && <div style={{fontFamily: TYPE, fontSize: 20, color: C.cream, marginTop: 10, textShadow: '0 1px 2px #000'}}>
          S05 · real terminal · {cast.source.split('/').slice(1, 4).join('/')}</div>}
      </div>
    </AbsoluteFill>
  );
};

// S shots of a terminal that can't be filmed: the run's real terminal.cast on the cabinet monitor, full frame, graded
// with the act. The recording plays through by `play` of the shot (to its end, or to the line `upTo` matches), then
// its last screen holds so it can be read. `cols`: the columns across the screen. `above`: push in on the bottom of
// the screen's text instead of its centre, ending with it at that height, above the lyric caption (two lines: y 896).
const TERMINAL_SHOTS = {
  S18b: {rec: castS18b, box: 'old', play: 0.6, cols: 66},
  // S24 (the new box's batch on its terminal, pushed in to "done" and "OK"; production log 113) was cut on Nov 27
  // (user: "delete S24 entirely and give its time to the "SOLD OUT" shop instead"); S25 now starts on its cue.
};
// `box`: whose screen it is. Each box has its own cabinet (timeline.cabinets, the user's picks: the new box's 1101, the
// old box's 1103; "Yes, 1101 means the new box"), and the old box's screen is worn (Monitor.jsx).
// The camera pushes in from the whole cabinet until the screen's text fills the picture, so the real text can be read
// (user, Nov 26, of S18b on animatic v16: "this appears to show a YuE2 run in error"; at the cabinet's full size the
// text was too small to read, so its "NOT MET" and "No YuE2 run attempted" didn't come across). Nothing is re-typeset.
const TERMINAL_PUSH = [6, 0.45];   // the push: from frame 6 to 45% of the shot, eased; it holds from there
// A pointer drawn over a capture (user, Nov 27: the tabs were closed from the keyboard, "add a mouse pointer on the
// tabs' "x" button"): the system arrow, tip at (x, y) in the recording's pixels, pressed in a little on a click.
const Pointer = ({x, y, press}) => (
  <svg style={{position: 'absolute', left: x, top: y, overflow: 'visible', transformOrigin: '0 0',
    transform: `scale(${press ? 0.86 : 1})`, filter: 'drop-shadow(1px 3px 2px rgba(0,0,0,0.45))'}}
    width={30} height={47} viewBox="0 0 12 19">
    <path d="M0.5 0.5 L0.5 16.2 L4.1 12.8 L6.6 18.4 L8.9 17.4 L6.4 11.9 L11.4 11.9 Z" fill="#fff" stroke="#000"
      strokeWidth="0.9" strokeLinejoin="round" />
  </svg>
);
const along = (path, f) => {
  if (f <= path[0][0]) return path[0].slice(1);
  for (let j = 0; j + 1 < path.length; j++) {
    const [f0, x0, y0] = path[j], [f1, x1, y1] = path[j + 1];
    if (f <= f1) {
      const u = interpolate(f, [f0, f1], [0, 1], {...clamp, easing: Easing.inOut(Easing.cubic)});
      return [x0 + (x1 - x0) * u, y0 + (y1 - y0) * u];
    }
  }
  return path[path.length - 1].slice(1);
};

// A real screen capture the user recorded (timeline "capture", from config/captures.json): the encode at full size, in
// segments (each from its own point in the recording), cropped to the 4:3 picture by eased keyframed boxes in the
// recording's pixels, with any drawn pointer and censor bars. Graded with its act like any footage. S12: the user's Mac.
// The user's camera footage takes the same path (kind "camera"): S09's three clips in one encode, S32's UPS display.
const CaptureShot = ({shot, cap}) => {
  const f = useCurrentFrame();
  const showLabels = useShow('labels');
  const k = cap.keys;
  const i = Math.max(0, k.findIndex((x, j) => j + 1 < k.length && f >= x.f && f < k[j + 1].f));
  const a = k[Math.min(i, k.length - 1)], b = k[Math.min(i + 1, k.length - 1)];
  const u = f >= k[k.length - 1].f ? 1 : interpolate(f, [a.f, b.f], [0, 1], {...clamp, easing: Easing.inOut(Easing.cubic)});
  const box = f >= k[k.length - 1].f ? k[k.length - 1].box : a.box.map((v, j) => v + (b.box[j] - v) * u);
  const [x, y, w] = box, sc = W / w;
  return (
    <AbsoluteFill style={{background: '#000', overflow: 'hidden'}}>
      <div style={{position: 'absolute', left: 0, top: 0, width: cap.size[0], height: cap.size[1], transformOrigin: '0 0',
        transform: `scale(${sc}) translate(${-x}px, ${-y}px)`}}>
        {cap.segments.map((g, j) => {
          const next = cap.segments[j + 1];
          return (
            <Sequence key={j} from={g.f} durationInFrames={next ? next.f - g.f : undefined} name={`capture segment ${j + 1}`}>
              <OffthreadVideo src={staticFile(cap.src)} muted trimBefore={g.trim} style={{width: cap.size[0], height: cap.size[1]}} />
            </Sequence>);
        })}
        {cap.mask && (() => {   // black everywhere but the windows shown (rounded rectangles cut out, even-odd)
          const r = cap.mask.r;
          const hole = ([x, y, w, h]) => `M${x + r},${y} H${x + w - r} A${r},${r} 0 0 1 ${x + w},${y + r} V${y + h - r} ` +
            `A${r},${r} 0 0 1 ${x + w - r},${y + h} H${x + r} A${r},${r} 0 0 1 ${x},${y + h - r} V${y + r} A${r},${r} 0 0 1 ${x + r},${y} Z`;
          const d = `M-4000,-4000 H8000 V7000 H-4000 Z ` +
            cap.mask.holes.filter((h) => f >= (h.from_f || 0)).map((h) => hole(h.box)).join(' ');
          return (
            <svg style={{position: 'absolute', left: 0, top: 0, overflow: 'visible'}} width={cap.size[0]} height={cap.size[1]}>
              <path d={d} fill="#000" fillRule="evenodd" />
            </svg>);
        })()}
        {cap.pointer && f < cap.pointer.until && (() => {
          const [px, py] = along(cap.pointer.path, f);
          return <Pointer x={px} y={py} press={cap.pointer.clicks.some((c) => f >= c && f < c + 2)} />;
        })()}
        {cap.redact.filter((r) => f >= r.from && f < r.to).map((r, j) => (
          <div key={j} style={{position: 'absolute', left: r.box[0], top: r.box[1], width: r.box[2], height: r.box[3],
            background: '#141210'}} />))}
      </div>
      {showLabels && <div style={{position: 'absolute', left: 30, top: 20, fontFamily: TYPE, fontSize: 20, color: C.cream,
        textShadow: '0 0 6px #000'}}>{shot.id} · {cap.kind === 'camera' ? 'real footage' : 'real screen capture'} · {cap.recording.split('/')[1]}</div>}
    </AbsoluteFill>
  );
};

const TerminalShot = ({shot, term: {rec, box, play, upTo, cols, above}, asset}) => {
  const frame = useCurrentFrame();
  const showLabels = useShow('labels');
  const dur = shot.to_frame - shot.from_frame;
  const last = upTo ? rec.events.findIndex((e) => upTo.test(e.text)) : -1;
  const events = last >= 0 ? rec.events.slice(0, last + 1) : rec.events;
  const T = last >= 0 ? rec.events[last].t : rec.duration_s;
  const p = Math.min(1, frame / Math.max(1, dur * play));
  let s = '';
  for (const e of events) { if (e.t > p * T) break; s += e.text; }
  const text = s.replace(/\r\n?/g, '\n').split('\n').slice(-22).join('\n');
  const H = 930, c = cutouts[asset], k = H / c.height, b = c.screen;
  const ox = (b.x + b.w / 2) * k - (c.width * k) / 2;                     // the point pushed in on, from the cabinet's centre:
  const oy = (above ? b.y + b.h * 0.92 : b.y + b.h / 2) * k - H / 2;     // the text's bottom (Monitor.jsx: 8% + 84%) or centre
  const ty = above ? above - 540 : 0;                                    // and where it ends up, from the picture's centre
  const S = Math.min(1380 / (b.w * 0.86 * k), 1040 / (b.h * 0.84 * k));                     // the text area fills the picture
  const push = interpolate(frame, [TERMINAL_PUSH[0], dur * TERMINAL_PUSH[1]], [0, 1], {...clamp, easing: Easing.inOut(Easing.cubic)});
  const sc = 1 + (S - 1) * push;
  return (
    <AbsoluteFill style={{background: '#1b1812', alignItems: 'center', justifyContent: 'center', filter: 'grayscale(1) contrast(1.08)'}}>
      <div style={{transform: `translate(${-ox * sc * push}px, ${(ty - oy * sc) * push}px) scale(${sc})`}}>
        <CabinetMonitor asset={asset} text={text} height={H} cols={cols} worn={box === 'old'} /></div>
      {showLabels && <div style={{position: 'absolute', left: 30, top: 20, fontFamily: TYPE, fontSize: 20, color: C.cream}}>
        {shot.id} · real terminal · {rec.source.split('/').slice(1, -1).join('/')}</div>}
    </AbsoluteFill>
  );
};

// A built scene's tag: its ID, and anything it still waits for (an insert to be filmed).
const SceneTag = ({shot}) => {
  if (!useShow('labels')) return null;
  const toCome = (shot.inserts || []).filter((x) => !(shot.insert_windows || []).some((w) => w.id === x.id && w.render));
  return (
    <div style={{position: 'absolute', left: 18, top: 16, fontFamily: TYPE, fontSize: 20, color: '#fff', background: 'rgba(0,0,0,0.55)',
      padding: '2px 10px'}}>{shot.id} · {shot.source}{toCome.length ? ` · insert to come: ${toCome.map((x) => x.id).join(', ')}` : ''}</div>
  );
};

// A V shot's generated clip, once the user has picked it (timeline "clip", from config/picks.json): the LTX-2.3 take,
// hard-linked into public/gen/clips/, filling the 4:3 picture from its first frame, muted, black-and-white with its act.
// A shot longer than its clip plays the clip slowed to fill it (timeline "clip_frames"): S25, 3.04 s of clip in 3.68 s
// of shot since S24 was cut (0.83x), rather than freezing on its last frame.
const Clip = ({shot}) => {
  const frames = shot.to_frame - shot.from_frame;
  const rate = shot.clip_frames && shot.clip_frames < frames ? shot.clip_frames / frames : 1;
  return (
    <AbsoluteFill style={{background: '#000'}}>
      <OffthreadVideo src={staticFile(`gen/clips/${shot.clip}.mp4`)} muted playbackRate={rate}
        style={{width: '100%', height: '100%', objectFit: 'cover', filter: shot.grade === 'bw' ? 'grayscale(1)' : undefined}} />
    </AbsoluteFill>
  );
};
// A rendered shot (user 2026-11-26: "Let's do some of these are as renders": S02, S14, S15, S18, S38): its Blender render
// (timeline "render", from config/renders.json; scenes/blender/shots/), encoded by scripts/encode_render.sh and
// hard-linked into public/renders/, filling the 4:3 picture, graded with its act like any footage.
const RenderClip = ({render}) => (
  <AbsoluteFill style={{background: '#000'}}>
    <OffthreadVideo src={staticFile(render.src)} muted trimBefore={render.trim || 0}
      style={{width: '100%', height: '100%', objectFit: 'cover'}} />
  </AbsoluteFill>
);
const Picture = ({shot, fps}) => (shot.render ? <RenderClip render={shot.render} /> : shot.clip ? <Clip shot={shot} /> : <Card shot={shot} fps={fps} />);

// The censor stamp on every V shot, held for the whole shot (brief, Visual system), after the real ones: round, with
// circular lettering around a seal (user: "GENERATED LOCALLY" around a seal evoking a GPU or RAM). The seal is a chip
// with its pins and a grid of cores. Worn-ink texture from a fixed noise, so it doesn't crawl. Drawn above the grade,
// so it stays red on black-and-white footage.
// The seal of the "RENDERED LOCALLY" stamp (user: "a triangulated 'default' cube in the middle"): Blender's default
// cube with a Triangulate modifier, as the default camera sees it (data/default_cube.json, from
// scenes/blender/default_cube_seal.py): its visible edges, the triangulation's diagonals thinner, a dot per vertex.
const CubeSeal = ({c, ink, box = 104}) => {
  const P = Object.fromEntries(Object.entries(defaultCube.points).map(([k, [x, y]]) => [k, [x * 1920, y * 1080]]));
  const used = [...new Set(defaultCube.edges.flatMap((e) => e.v.map(String)))];
  const xs = used.map((k) => P[k][0]), ys = used.map((k) => P[k][1]);
  const x0 = Math.min(...xs), x1 = Math.max(...xs), y0 = Math.min(...ys), y1 = Math.max(...ys);
  const k = box / Math.max(x1 - x0, y1 - y0);
  const at = (v) => [c + (P[v][0] - (x0 + x1) / 2) * k, c + (P[v][1] - (y0 + y1) / 2) * k];
  return (
    <g stroke={ink} strokeLinecap="round" strokeLinejoin="round">
      {defaultCube.edges.map((e, i) => {
        const [a, b] = e.v.map(String).map(at);
        return <line key={i} x1={a[0]} y1={a[1]} x2={b[0]} y2={b[1]} strokeWidth={e.diagonal ? 2.5 : 5} />;
      })}
      {used.map((v) => { const [x, y] = at(v); return <circle key={v} cx={x} cy={y} r={4.5} fill={ink} stroke="none" />; })}
    </g>
  );
};
const ChipSeal = ({c, ink}) => {
  const pins = [-30, -18, -6, 6, 18, 30];
  return (<g>
    <rect x={c - 38} y={c - 38} width={76} height={76} rx={6} fill="none" stroke={ink} strokeWidth={5} />
    {pins.map((d) => (
      <g key={d} stroke={ink} strokeWidth={4} strokeLinecap="round">
        <line x1={c + d} y1={c - 40} x2={c + d} y2={c - 54} /><line x1={c + d} y1={c + 40} x2={c + d} y2={c + 54} />
        <line x1={c - 40} y1={c + d} x2={c - 54} y2={c + d} /><line x1={c + 40} y1={c + d} x2={c + 54} y2={c + d} />
      </g>))}
    {[0, 1, 2, 3].flatMap((i) => [0, 1, 2, 3].map((j) => (
      <rect key={`${i}${j}`} x={c - 26 + i * 13.5} y={c - 26 + j * 13.5} width={10} height={10} fill={ink} />)))}
  </g>);
};
const Stamp = ({size = 290, top = 'GENERATED', bottom = 'LOCALLY', seal = 'chip', rotate = -11, id = 'gen'}) => {
  const c = 150, rTop = 93, rBot = 118, ink = C.red;
  return (
    <svg width={size} height={size} viewBox="0 0 300 300" style={{position: 'absolute', top: 26, right: 30,
      transform: `rotate(${rotate}deg)`, opacity: 0.9}}>
      <defs>
        <path id={`stampTop${id}`} d={`M ${c - rTop} ${c} A ${rTop} ${rTop} 0 0 1 ${c + rTop} ${c}`} />
        <path id={`stampBot${id}`} d={`M ${c - rBot} ${c} A ${rBot} ${rBot} 0 0 0 ${c + rBot} ${c}`} />
        <filter id={`stampInk${id}`} x="-5%" y="-5%" width="110%" height="110%">
          <feTurbulence type="fractalNoise" baseFrequency="0.75" numOctaves="2" seed="11" result="n" />
          <feColorMatrix in="n" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 -5 3.4" result="wear" />
          <feComposite in="SourceGraphic" in2="wear" operator="in" result="worn" />
          <feTurbulence type="fractalNoise" baseFrequency="0.04" numOctaves="1" seed="3" result="w" />
          <feDisplacementMap in="worn" in2="w" scale="3" />
        </filter>
      </defs>
      <g filter={`url(#stampInk${id})`}>
        <circle cx={c} cy={c} r={140} fill="none" stroke={ink} strokeWidth={8} />
        <circle cx={c} cy={c} r={128} fill="none" stroke={ink} strokeWidth={2.5} />
        <circle cx={c} cy={c} r={80} fill="none" stroke={ink} strokeWidth={4} />
        <text fill={ink} fontFamily={HEAD} fontWeight={700} fontSize={36} letterSpacing="4">
          <textPath href={`#stampTop${id}`} startOffset="50%" textAnchor="middle">{top}</textPath></text>
        <text fill={ink} fontFamily={HEAD} fontWeight={700} fontSize={36} letterSpacing="4">
          <textPath href={`#stampBot${id}`} startOffset="50%" textAnchor="middle">{bottom}</textPath></text>
        {[-1, 1].map((k) => (
          <text key={k} x={c + k * 106} y={c + 9} fill={ink} fontSize={24} textAnchor="middle">★</text>))}
        {seal === 'cube' ? <CubeSeal c={c} ink={ink} /> : <ChipSeal c={c} ink={ink} />}
      </g>
    </svg>
  );
};
// The stamp sits on the picture: in S06 it follows the picture as it docks beside the monitor and opens with its iris.
const StampLayer = ({shot}) => {
  if (!useShow('stamps')) return null;
  const f = useCurrentFrame();
  const m = shot.panel && shot.panel.style === 'monitor' ? splitAmount(shot, f) : 0;
  return (
    <AbsoluteFill style={{transformOrigin: '100% 50%', transform: m ? `scale(${1 - 0.42 * m})` : undefined}}>
      <Iris shot={shot} which="in"><Stamp /></Iris>
    </AbsoluteFill>
  );
};

// The "RENDERED LOCALLY" stamp on every rendered shot and rendered insert (user: "Make a 'RENDERED LOCALLY' censor
// stamp for these"), the generated stamp's twin, held while the render is on screen: not over a G insert cut into it.
export const RenderStamp = () => <Stamp top="RENDERED" bottom="LOCALLY" seal="cube" rotate={8} id="ren" />;
const RenderStampLayer = ({shot}) => {
  if (!useShow('stamps')) return null;
  const f = useCurrentFrame();
  const covered = (shot.insert_windows || []).some((w) => !w.render && f >= w.from && f < w.from + w.frames)
    || ((TRANSITIONS[shot.id] || {}).in === 'newspaper' && f < PAPER_HOLD);   // S11: not over the S10 newspaper
  return covered ? null : <AbsoluteFill><RenderStamp /></AbsoluteFill>;
};

const Caption = ({text}) => (
  <div style={{position: 'absolute', left: 0, right: 0, bottom: 64, display: 'flex', justifyContent: 'center'}}>
    <div style={{maxWidth: 1260, background: C.ink, color: C.cream, fontFamily: TYPE, fontSize: 40, lineHeight: 1.25,
      padding: '10px 26px', textAlign: 'center'}}>{text}</div>
  </div>
);

const Strip = ({timeline}) => {
  const frame = useCurrentFrame();
  if (!useShow('strip')) return null;
  const total = timeline.duration_s;
  const now = frame / timeline.fps;
  return (
    <div style={{position: 'absolute', left: 0, width: W, bottom: 0, height: 12, display: 'flex', opacity: 0.85}}>
      {timeline.segments.map((s, i) => (
        <div key={i} title={s.name} style={{width: `${((s.end - s.start) / total) * 100}%`, height: '100%',
          background: s.name.startsWith('song') ? C.buff : '#3a352b', borderRight: `2px solid ${C.ink}`}} />))}
      <div style={{position: 'absolute', left: `${(now / total) * 100}%`, top: -6, width: 4, height: 30, background: C.red}} />
    </div>
  );
};

const gateDock = (timeline, frame) => {
  const s = timeline.shots.find((x) => x.panel && x.panel.style !== 'monitor' && frame >= x.from_frame && frame < x.to_frame);
  if (!s) return 0;
  const end = s.to_frame - s.panel.slide_out_frames;
  return interpolate(frame, [end, s.to_frame], [1, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
};

// ---- The grade (brief, Visual system): black-and-white for Act 1, faded two-strip Technicolor from S28 to the end
// (Act 3's return to black-and-white went with Act 3 on Nov 26, brief rev 86), and
// film grain, a slight gate weave, flicker and occasional dust over all of it, so real and generated footage sit
// together. Transitions (brief, Transitions) are straight cuts except these; Start -> S03 is the countdown itself.
// PAPER_HOLD: the newspaper stays up 2 s into S11 so its Altman quote can be read (user: "let it eat into S11, but not
// quite that much", of about 3 s; production log 106). It was 10 frames.
const IRIS_FRAMES = 12, BLOOM_FRAMES = 12, WHIP_FRAMES = 6, PAPER_SPIN = 14, PAPER_HOLD = 48;
// The S32 -> S33 drain and the S37 -> S38 whip pan went with Act 3 (brief rev 86); 'drain' and 'whip' stay available.
const TRANSITIONS = {S06: {in: 'iris'}, S11: {in: 'newspaper'}, S28: {in: 'bloom'}, S40: {out: 'iris'}};
const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'};

const FilmDefs = () => (
  <svg width={0} height={0} style={{position: 'absolute'}}>
    <filter id="twostrip" colorInterpolationFilters="sRGB">
      {/* two-strip: no true blue (greens go cyan, reds orange), blacks lifted a little for the fade */}
      <feColorMatrix type="matrix" values="0.80 0.18 0.02 0 0.04  0.10 0.62 0.28 0 0.03  0.05 0.45 0.45 0 0.03  0 0 0 1 0" />
    </filter>
    <filter id="whip" x="-20%" y="0" width="140%" height="100%"><feGaussianBlur stdDeviation="46 0" /></filter>
  </svg>
);

// A shot's grade, with the grade transitions (S28 blooms into colour; a 'drain' goes back) and a whip pan's motion.
const Graded = ({shot, children}) => {
  const f = useCurrentFrame();
  const dur = shot.to_frame - shot.from_frame, tr = TRANSITIONS[shot.id] || {};
  let colour = shot.grade === 'technicolor' ? 1 : 0;   // 1: two-strip colour, 0: black-and-white
  if (tr.in === 'bloom') colour = interpolate(f, [0, BLOOM_FRAMES], [0, 1], clamp);
  if (tr.in === 'drain') colour = interpolate(f, [0, BLOOM_FRAMES], [1, 0], clamp);
  let x = 0;
  if (tr.out === 'whip' && f >= dur - WHIP_FRAMES) x = -interpolate(f, [dur - WHIP_FRAMES, dur], [0, W], clamp);
  if (tr.in === 'whip' && f < WHIP_FRAMES) x = interpolate(f, [0, WHIP_FRAMES], [W, 0], clamp);
  const filter = (colour > 0 ? `url(#twostrip) saturate(0.9) grayscale(${(1 - colour).toFixed(3)})` : 'grayscale(1)')
    + ' contrast(1.06)' + (x ? ' url(#whip)' : '');
  return <AbsoluteFill style={{filter, transform: x ? `translateX(${x}px)` : undefined}}>{children}</AbsoluteFill>;
};

// Iris in (S06, the picture opening beside the S05 monitor) and iris out (S40 closing into the end card).
const Iris = ({shot, children, which = 'both'}) => {
  const f = useCurrentFrame();
  const dur = shot.to_frame - shot.from_frame, tr = TRANSITIONS[shot.id] || {};
  let r = null;
  if (which !== 'out' && tr.in === 'iris' && f < IRIS_FRAMES) r = interpolate(f, [0, IRIS_FRAMES], [0, 76], clamp);
  if (which !== 'in' && tr.out === 'iris' && f >= dur - IRIS_FRAMES) r = interpolate(f, [dur - IRIS_FRAMES, dur - 1], [76, 0], clamp);
  return r == null ? children : <AbsoluteFill style={{clipPath: `circle(${r.toFixed(2)}% at 50% 50%)`}}>{children}</AbsoluteFill>;
};

// Grain (a new noise field each frame), flicker, a soft vignette, and now and then a speck of dust or a hair.
const FilmTexture = () => {
  const f = useCurrentFrame();
  const specks = [];
  if (random(`dust-${f}`) < 0.22) {
    const n = 1 + Math.floor(random(`dn-${f}`) * 3);
    for (let i = 0; i < n; i++) specks.push({x: random(`dx-${f}-${i}`) * W, y: random(`dy-${f}-${i}`) * 1080,
      r: 1.5 + random(`dr-${f}-${i}`) * 4, light: random(`dl-${f}-${i}`) < 0.35});
  }
  const hair = random(`hair-${f}`) < 0.03;
  const fl = (random(`fl-${f}`) - 0.5) * 0.06;
  const hx = random(`hx-${f}`) * (W - 140), hy = random(`hy-${f}`) * 900;
  return (
    <AbsoluteFill style={{pointerEvents: 'none'}}>
      <svg width={W} height={1080} style={{position: 'absolute', inset: 0, mixBlendMode: 'overlay', opacity: 0.42}}>
        <filter id={`grain${f}`}><feTurbulence type="fractalNoise" baseFrequency="0.8" numOctaves="2" seed={f % 997} />
          <feColorMatrix type="saturate" values="0" /></filter>
        <rect width={W} height={1080} filter={`url(#grain${f})`} />
      </svg>
      <AbsoluteFill style={{background: fl > 0 ? `rgba(255,250,235,${fl})` : `rgba(0,0,0,${-fl})`}} />
      <AbsoluteFill style={{background: 'radial-gradient(ellipse at center, transparent 58%, rgba(0,0,0,0.32) 100%)'}} />
      {specks.map((d, i) => (
        <div key={i} style={{position: 'absolute', left: d.x, top: d.y, width: d.r * 2, height: d.r * 1.6, borderRadius: '50%',
          background: d.light ? 'rgba(255,252,240,0.85)' : 'rgba(10,8,6,0.8)'}} />))}
      {hair && (
        <svg width={W} height={1080} style={{position: 'absolute', inset: 0}}>
          <path d={`M ${hx} ${hy} q 40 ${30 + random(`hq-${f}`) * 60} 10 ${90 + random(`hl-${f}`) * 80} t 30 60`}
            stroke="rgba(10,8,6,0.75)" strokeWidth={1.6} fill="none" />
        </svg>)}
    </AbsoluteFill>
  );
};
// The gate weave moves by whole pixels (user, Nov 27: "the slides are flickering on pixel boundaries -- probably the same
// subpixel issue that was previously fixed in the other songs"; folks-like-us and Sugar Push round their offsets the same
// way). A fractional offset re-rasterizes every text edge at a new sub-pixel phase each frame; a whole-pixel one shifts
// the same pixels. The 1.006 overscan stays constant, so it never changes the sampling between frames. Production log 154.
const weave = (f) => `translate(${Math.round(1.1 * Math.sin(f * 0.9) + 0.6 * Math.sin(f * 2.3 + 1))}px, ` +
  `${Math.round(0.8 * Math.sin(f * 0.7 + 2) + 0.5 * Math.sin(f * 1.7))}px) scale(1.006)`;

export const Animatic = ({timeline, monitorAsset}) => {
  const {fps} = timeline;
  const frame = useCurrentFrame();
  const d = gateDock(timeline, frame);   // 1: docked right at 75% beside a panel; 0: full frame
  const panelShot = timeline.shots.find((x) => x.panel && x.panel.style !== 'monitor');   // an ungraded side panel
  const show = {captions: useShow('captions'), stamps: useShow('stamps'), audio: useShow('audio')};   // Bare.jsx
  return (
    <AbsoluteFill style={{background: '#000'}}>
      {panelShot && (
        <Sequence from={panelShot.from_frame} durationInFrames={panelShot.to_frame - panelShot.from_frame} name="S05 panel">
          <Panel shot={panelShot} fps={fps} />
        </Sequence>)}
      {/* the 4:3 picture, the whole frame, in a thin rounded gate */}
      <div style={{position: 'absolute', left: 0, top: 0, width: W, height: 1080, overflow: 'hidden', borderRadius: 26,
        boxShadow: `inset 0 0 0 3px ${C.cream}`, transformOrigin: '0 0',
        transform: `translate(${(W - 0.75 * W) * d}px, ${135 * d}px) scale(${1 - 0.25 * d})`}}>
        <FilmDefs />
        <AbsoluteFill style={{transform: weave(frame)}}>
          {timeline.shots.map((shot) => (
            <Sequence key={shot.id} from={shot.from_frame} durationInFrames={Math.max(1, shot.to_frame - shot.from_frame)} name={shot.id}>
              <ShotDuration.Provider value={Math.max(1, shot.to_frame - shot.from_frame)}>
              <Graded shot={shot}><Iris shot={shot} which="out">
                {shot.panel && shot.panel.style === 'monitor'
                  ? <MonitorSplit shot={shot} fps={fps} asset={monitorAsset || shot.panel.cabinet}><Picture shot={shot} fps={fps} /></MonitorSplit>
                  : TERMINAL_SHOTS[shot.id] && (monitorAsset || timeline.cabinets)
                    ? <TerminalShot shot={shot} term={TERMINAL_SHOTS[shot.id]} asset={monitorAsset || timeline.cabinets[`${TERMINAL_SHOTS[shot.id].box}_box`]} />
                  : shot.capture
                    ? <CaptureShot shot={shot} cap={shot.capture} />
                  : shot.render
                    ? <RenderClip render={shot.render} />
                  : SCENES[shot.id]
                    ? <>{(() => { const S = SCENES[shot.id]; return <S shot={shot} />; })()}<SceneTag shot={shot} /></>
                    : <Picture shot={shot} fps={fps} />}
                {/* a G insert cut into a shot at its cue (S38: the 5090's memory bar on "I've got plenty") */}
                {(shot.insert_windows || []).filter((w) => w.render || SCENES[w.id]).map((w) => (
                  <Sequence key={w.id} from={w.from} durationInFrames={w.frames} name={`insert ${w.id}`}>
                    <ShotDuration.Provider value={w.frames}>
                      {w.render ? <RenderClip render={w.render} />
                        : <>{(() => { const S = SCENES[w.id]; return <S shot={shot} />; })()}<SceneTag shot={{...shot, id: w.id, source: 'G', inserts: []}} /></>}
                    </ShotDuration.Provider>
                  </Sequence>))}
              </Iris></Graded>
              {shot.source.includes('V') && <StampLayer shot={shot} />}
              {(shot.render || (shot.underlay && shot.underlay.render)) && <RenderStampLayer shot={shot} />}
              {show.stamps && (shot.insert_windows || []).filter((w) => w.render).map((w) => (
                <Sequence key={`stamp${w.id}`} from={w.from} durationInFrames={w.frames} name={`stamp ${w.id}`}><AbsoluteFill><RenderStamp /></AbsoluteFill></Sequence>))}
              </ShotDuration.Provider>
            </Sequence>
          ))}
          {timeline.shots.filter((x) => (TRANSITIONS[x.id] || {}).in === 'newspaper').map((x) => (
            <Sequence key={`paper${x.id}`} from={x.from_frame - PAPER_SPIN} durationInFrames={PAPER_SPIN + PAPER_HOLD} name={`newspaper into ${x.id}`}>
              <Newspaper spin={PAPER_SPIN} />
            </Sequence>))}
        </AbsoluteFill>
        <FilmTexture />
        {/* burned in for the sung lines only (user, Nov 27: "remove the burned-in captions from the spoken parts"); the
            announcer's intro and tag stay in the timeline's captions, for the captions file */}
        {show.captions && timeline.captions.map((c, i) => c.stem === 'Spoken' ? null : (
          <Sequence key={`c${i}`} from={Math.round(c.start * fps)} durationInFrames={Math.max(1, Math.round((c.end - c.start) * fps))} name={`caption ${c.section}`}>
            <Caption text={c.text} />
          </Sequence>
        ))}
      </div>
      <Strip timeline={timeline} />
      {show.audio && timeline.audio.map((a, i) => (
        <Sequence key={`a${i}`} from={Math.round(a.at * fps)} durationInFrames={Math.round((a.to - a.from) * fps)} name={a.what}>
          <Audio src={staticFile(a.src)} trimBefore={Math.round(a.from * fps)} durationInFrames={Math.round((a.to - a.from) * fps)}
            volume={a.gain == null && !a.fade_out_s ? undefined : (fr) => (a.gain ?? 1) * (a.fade_out_s
              ? interpolate(fr, [Math.round((a.to - a.from - a.fade_out_s) * fps), Math.round((a.to - a.from) * fps)], [1, 0], clamp) : 1)} />
        </Sequence>
      ))}
    </AbsoluteFill>
  );
};
