import {AbsoluteFill, Audio, OffthreadVideo, Sequence, interpolate, staticFile, useCurrentFrame} from 'remotion';
import cast from './data/cast_take.json';
import castS18b from './data/cast_s18b.json';
import cutouts from './data/monitor_cutouts.json';
import {SCENES} from './scenes/Scenes.jsx';
import {Img} from 'remotion';
import {loadFont as loadOswald} from '@remotion/google-fonts/Oswald';
import {loadFont as loadCourier} from '@remotion/google-fonts/CourierPrime';

// The brief's visual system: a 4:3 picture pillarboxed in 16:9 with a thin rounded gate; cream, black, ration-book
// buff and one red; a condensed poster sans for headlines and a typewriter face for data and captions.
const {fontFamily: HEAD} = loadOswald('normal', {weights: ['500', '700'], subsets: ['latin']});
const {fontFamily: TYPE} = loadCourier('normal', {weights: ['400', '700'], subsets: ['latin']});
const C = {cream: '#f3ead3', paper: '#fbf6e8', ink: '#1d1a14', buff: '#d8c39a', red: '#b3261e', muted: '#6b6250'};
const SOURCE = {G: 'Remotion graphic', S: 'screen capture', C: 'camera', V: 'generated video', A: 'audio event'};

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
      <div style={{fontFamily: TYPE, fontSize: 31, marginTop: 24, lineHeight: 1.35, maxHeight: 470, overflow: 'hidden'}}>{shot.picture}</div>
      <div style={{position: 'absolute', left: 72, bottom: 190, fontFamily: TYPE, fontSize: 24, color: C.muted, lineHeight: 1.5}}>
        <div>{shot.segment.toUpperCase()} · {tech ? 'TECHNICOLOR' : 'BLACK-AND-WHITE'} · {(shot.end - shot.start).toFixed(2)} s</div>
        <div>master {tc(shot.start + frame / fps, fps)}{mixAt != null ? `   ·   mix ${mixAt.toFixed(2)} s` : ''}</div>
      </div>
      {(shot.inserts || shot.merged_from || shot.underlay) && (
        <div style={{position: 'absolute', left: 72, right: 72, top: 600, fontFamily: TYPE, fontSize: 24, lineHeight: 1.35,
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

// S03: a newsreel leader counting 5 to 1 on the fanfare's beats, then the title card.
const Countdown = ({shot, fps}) => {
  const frame = useCurrentFrame();
  const s = frame / fps, {beat_s, title_at} = shot.countdown;
  const n = 5 - Math.floor(s / beat_s);
  return (
    <AbsoluteFill style={{background: C.ink, color: C.cream, alignItems: 'center', justifyContent: 'center', filter: 'grayscale(1)'}}>
      {s < title_at ? (<>
        <div style={{position: 'absolute', width: 720, height: 720, borderRadius: '50%', border: `10px solid ${C.cream}`}} />
        <div style={{position: 'absolute', width: 2, height: 1080, background: C.cream}} />
        <div style={{position: 'absolute', width: 1440, height: 2, background: C.cream}} />
        <div style={{fontFamily: HEAD, fontWeight: 700, fontSize: 420, lineHeight: 1}}>{n}</div>
      </>) : (<div style={{textAlign: 'center'}}>
        <div style={{fontFamily: HEAD, fontWeight: 700, fontSize: 150, letterSpacing: '0.04em'}}>RATION YOUR RAM</div>
        <div style={{fontFamily: TYPE, fontSize: 48, marginTop: 10}}>A Public Service Message</div>
      </div>)}
      <div style={{position: 'absolute', left: 72, bottom: 190, fontFamily: TYPE, fontSize: 22, color: C.buff}}>
        S03 over {shot.underlay.id}: {shot.underlay.picture}</div>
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

// S05's monitor as a generated still (FLUX.2 [dev], cut out by scripts/cutouts.py), with the real terminal text
// composited onto its blank screen through the screen's own mask (production log 69). Every word on it is Remotion's.
const CabinetMonitor = ({asset, text, height = 790, cols = 0}) => {
  const c = cutouts[asset];
  const k = height / c.height, w = c.width * k, b = c.screen;
  const mask = `url(${staticFile(`gen/${asset}_screen_alpha.png`)})`;
  return (
    <div style={{position: 'relative', width: w, height}}>
      <Img src={staticFile(`gen/${asset}_cabinet.png`)} style={{position: 'absolute', inset: 0, width: w, height}} />
      <div style={{position: 'absolute', inset: 0, WebkitMaskImage: mask, maskImage: mask, WebkitMaskSize: '100% 100%',
        maskSize: '100% 100%'}}>
        <div style={{position: 'absolute', inset: 0, background: '#0b0e0b'}} />
        <pre style={{position: 'absolute', left: (b.x + b.w * 0.07) * k, top: (b.y + b.h * 0.08) * k, width: b.w * 0.86 * k,
          height: b.h * 0.84 * k, overflow: 'hidden', margin: 0, fontFamily: TYPE,
          // cols: fit that many monospace columns across the screen (Courier's advance is 0.6 em); else S05's size
          fontSize: cols ? (b.w * 0.86 * k) / (cols * 0.6) : Math.round(b.w * k / 34),
          lineHeight: 1.3, color: '#dcf3d6', whiteSpace: 'pre-wrap', wordBreak: 'break-all',
          textShadow: '0 0 6px rgba(200,255,200,0.5)', display: 'flex', flexDirection: 'column', justifyContent: 'flex-end'}}>{text}</pre>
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

// The monitor beside the newsreel, inside the gate; it slides out over the shot's last frames as Verse 1 starts.
const MonitorSplit = ({shot, fps, asset, children}) => {
  const frame = useCurrentFrame();
  const dur = shot.to_frame - shot.from_frame, n = shot.panel.slide_out_frames;
  const p = Math.min(1, frame / Math.max(1, dur - n));
  const m = interpolate(frame, [dur - n, dur], [1, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});   // 1: shown
  const text = castText(p * cast.duration_s).split('\n').slice(-24).join('\n');
  return (
    <AbsoluteFill>
      <div style={{position: 'absolute', inset: 0, transformOrigin: '100% 50%', transform: `scale(${1 - 0.42 * m})`}}>{children}</div>
      <div style={{position: 'absolute', left: 48 - 760 * (1 - m), top: 145, filter: 'grayscale(1) contrast(1.08)'}}>
        {asset ? <CabinetMonitor asset={asset} text={text} /> : <Monitor text={text} />}
        <div style={{fontFamily: TYPE, fontSize: 20, color: C.cream, marginTop: 10, textShadow: '0 1px 2px #000'}}>
          S05 · real terminal · {cast.source.split('/').slice(1, 4).join('/')}</div>
      </div>
    </AbsoluteFill>
  );
};

// S shots of a terminal that can't be filmed: the run's real terminal.cast on the cabinet monitor, full frame, graded
// with the act. The recording plays through by 60% of the shot, then its last screen holds so it can be read.
const TERMINAL_SHOTS = {S18b: castS18b};
const cabinetOf = (timeline) => timeline.shots.find((x) => x.panel && x.panel.cabinet)?.panel.cabinet;
const TerminalShot = ({shot, rec, asset}) => {
  const frame = useCurrentFrame();
  const dur = shot.to_frame - shot.from_frame;
  const p = Math.min(1, frame / Math.max(1, dur * 0.6));
  let s = '';
  for (const e of rec.events) { if (e.t > p * rec.duration_s) break; s += e.text; }
  const text = s.replace(/\r\n?/g, '\n').split('\n').slice(-22).join('\n');
  return (
    <AbsoluteFill style={{background: '#1b1812', alignItems: 'center', justifyContent: 'center', filter: 'grayscale(1) contrast(1.08)'}}>
      <CabinetMonitor asset={asset} text={text} height={930} cols={rec.cols || 66} />
      <div style={{position: 'absolute', left: 30, top: 20, fontFamily: TYPE, fontSize: 20, color: C.cream}}>
        {shot.id} · real terminal · {rec.source.split('/').slice(1, 3).join('/')}</div>
    </AbsoluteFill>
  );
};

// A built scene's tag: its ID, and anything it still waits for (an insert to be filmed).
const SceneTag = ({shot}) => (
  <div style={{position: 'absolute', left: 18, top: 16, fontFamily: TYPE, fontSize: 20, color: '#fff', background: 'rgba(0,0,0,0.55)',
    padding: '2px 10px'}}>{shot.id} · {shot.source}{(shot.inserts || []).length ? ` · insert to come: ${shot.inserts.map((x) => x.id).join(', ')}` : ''}</div>
);

// A V shot's generated clip, once the user has picked it (timeline "clip", from config/picks.json): the LTX-2.3 take,
// hard-linked into public/gen/clips/, filling the 4:3 picture from its first frame, muted, black-and-white with its act.
const Clip = ({shot}) => (
  <AbsoluteFill style={{background: '#000'}}>
    <OffthreadVideo src={staticFile(`gen/clips/${shot.clip}.mp4`)} muted
      style={{width: '100%', height: '100%', objectFit: 'cover', filter: shot.grade === 'bw' ? 'grayscale(1)' : undefined}} />
  </AbsoluteFill>
);
const Picture = ({shot, fps}) => (shot.clip ? <Clip shot={shot} /> : <Card shot={shot} fps={fps} />);

const Stamp = () => (
  <div style={{position: 'absolute', top: 40, right: 44, transform: 'rotate(-7deg)', color: C.red,
    border: `5px solid ${C.red}`, fontFamily: HEAD, fontWeight: 700, fontSize: 44, padding: '2px 16px',
    letterSpacing: '0.12em', background: 'rgba(251,246,232,0.85)'}}>GENERATED</div>
);

const Caption = ({text}) => (
  <div style={{position: 'absolute', left: 0, right: 0, bottom: 64, display: 'flex', justifyContent: 'center'}}>
    <div style={{maxWidth: 1260, background: C.ink, color: C.cream, fontFamily: TYPE, fontSize: 40, lineHeight: 1.25,
      padding: '10px 26px', textAlign: 'center'}}>{text}</div>
  </div>
);

const Strip = ({timeline}) => {
  const frame = useCurrentFrame();
  const total = timeline.duration_s;
  const now = frame / timeline.fps;
  return (
    <div style={{position: 'absolute', left: 240, width: 1440, bottom: 14, height: 18, display: 'flex'}}>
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

export const Animatic = ({timeline, monitorAsset}) => {
  const {fps} = timeline;
  const frame = useCurrentFrame();
  const d = gateDock(timeline, frame);   // 1: docked right at 75% beside a panel; 0: centred, full size
  const panelShot = timeline.shots.find((x) => x.panel && x.panel.style !== 'monitor');   // an ungraded side panel
  return (
    <AbsoluteFill style={{background: '#000'}}>
      {panelShot && (
        <Sequence from={panelShot.from_frame} durationInFrames={panelShot.to_frame - panelShot.from_frame} name="S05 panel">
          <Panel shot={panelShot} fps={fps} />
        </Sequence>)}
      {/* 4:3 picture, pillarboxed, thin rounded gate */}
      <div style={{position: 'absolute', left: 0, top: 0, width: 1440, height: 1080, overflow: 'hidden', borderRadius: 26,
        boxShadow: `inset 0 0 0 3px ${C.cream}`, transformOrigin: '0 0',
        transform: `translate(${240 + 570 * d}px, ${135 * d}px) scale(${1 - 0.25 * d})`}}>
        {timeline.shots.map((shot) => (
          <Sequence key={shot.id} from={shot.from_frame} durationInFrames={Math.max(1, shot.to_frame - shot.from_frame)} name={shot.id}>
            {shot.panel && shot.panel.style === 'monitor'
              ? <MonitorSplit shot={shot} fps={fps} asset={monitorAsset || shot.panel.cabinet}><Picture shot={shot} fps={fps} />{shot.source.includes('V') && <Stamp />}</MonitorSplit>
              : TERMINAL_SHOTS[shot.id] && (monitorAsset || cabinetOf(timeline))
                ? <TerminalShot shot={shot} rec={TERMINAL_SHOTS[shot.id]} asset={monitorAsset || cabinetOf(timeline)} />
              : SCENES[shot.id]
                ? <>{(() => { const S = SCENES[shot.id]; return <S shot={shot} />; })()}<SceneTag shot={shot} /></>
                : <><Picture shot={shot} fps={fps} />{shot.source.includes('V') && <Stamp />}</>}
          </Sequence>
        ))}
        {timeline.captions.map((c, i) => (
          <Sequence key={`c${i}`} from={Math.round(c.start * fps)} durationInFrames={Math.max(1, Math.round((c.end - c.start) * fps))} name={`caption ${c.section}`}>
            <Caption text={c.text} />
          </Sequence>
        ))}
      </div>
      <Strip timeline={timeline} />
      {timeline.audio.map((a, i) => (
        <Sequence key={`a${i}`} from={Math.round(a.at * fps)} durationInFrames={Math.round((a.to - a.from) * fps)} name={a.what}>
          <Audio src={staticFile(a.src)} trimBefore={Math.round(a.from * fps)} durationInFrames={Math.round((a.to - a.from) * fps)} />
        </Sequence>
      ))}
    </AbsoluteFill>
  );
};
