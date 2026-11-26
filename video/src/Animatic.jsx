import {AbsoluteFill, Audio, Sequence, interpolate, staticFile, useCurrentFrame} from 'remotion';
import cast from './data/cast_take.json';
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
  const s = timeline.shots.find((x) => x.panel && frame >= x.from_frame && frame < x.to_frame);
  if (!s) return 0;
  const end = s.to_frame - s.panel.slide_out_frames;
  return interpolate(frame, [end, s.to_frame], [1, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
};

export const Animatic = ({timeline}) => {
  const {fps} = timeline;
  const frame = useCurrentFrame();
  const d = gateDock(timeline, frame);   // 1: docked right at 75% beside a panel; 0: centred, full size
  const panelShot = timeline.shots.find((x) => x.panel);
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
            <Card shot={shot} fps={fps} />
            {shot.source.includes('V') && <Stamp />}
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
