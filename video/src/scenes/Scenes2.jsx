import {AbsoluteFill, interpolate, random, spring, useCurrentFrame, useVideoConfig} from 'remotion';
import {ShotDuration, useShotDuration} from '../shot.js';
import {C, HEAD, Halftone, SX, Stage, T, TYPE, W, money} from '../theme.js';
import facts from '../data/facts.json';
import timeline from '../data/timeline.json';
import {header, Staff, voiceBars} from './Sheet.jsx';

// More G scenes (production log 72), each filling the 4:3 picture (1440 x 1080; the Stage, theme.js), graded black-and-white like their acts.
// Numbers come only from facts.json (scripts/build_facts.py: run folders, logs, config/prices.json, config/claims.json).
// A value still waiting on a source or on the user shows as "TO COME" rather than a guess.

const ease = (f, a, b) => interpolate(f, [a, b], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
const BW = {filter: 'grayscale(1)'};
const Cite = ({children, dark}) => (
  <div style={{position: 'absolute', right: 36, top: 22, fontFamily: TYPE, fontSize: 21, color: dark ? C.buff : C.muted,
    maxWidth: 760, textAlign: 'right'}}>{children}</div>
);
const clock = (s) => `${Math.floor(s / 60)}:${String(Math.round(s % 60)).padStart(2, '0')}`;
const Rays = ({color = 'rgba(0,0,0,0.07)', cx = W / 2, cy = 1300}) => (
  <svg style={{position: 'absolute', inset: 0}} width={W} height={1080}>
    {Array.from({length: 18}, (_, i) => {
      const a0 = Math.PI + (i / 18) * Math.PI, a1 = a0 + Math.PI / 36;
      return <path key={i} d={`M ${cx} ${cy} L ${cx + 3000 * Math.cos(a0)} ${cy + 3000 * Math.sin(a0)} L ${cx + 3000 * Math.cos(a1)} ${cy + 3000 * Math.sin(a1)} Z`} fill={color} />;
    })}
  </svg>
);

// Act 2a's section names (config/song.toml) as the board prints them.
const SECTION = {verse1: 'verse 1', verse1_chorus: 'verse 1 + chorus', song_take: 'whole song'};

// ---- S27b: every Act 2a batch, the key it was asked for and the key each take landed in, filling in like a board.
export const KeyBoard = () => {
  const f = useCurrentFrame();
  const durationInFrames = useShotDuration();
  const k = facts.act2a_keys, bs = k.batches;
  const fill = durationInFrames * 0.55, per = fill / bs.length;
  const stamp = ease(f, durationInFrames * 0.58, durationInFrames * 0.7);
  const KEYS = ['C major', 'Db major', 'D major', 'G minor', 'Bb minor', 'A minor', 'Gb major', 'E minor'];
  return (
    <AbsoluteFill style={{background: C.ink, ...BW}}>
      <Stage>
      <div style={{position: 'absolute', left: 60, top: 36, fontFamily: HEAD, fontWeight: 700, fontSize: 52, color: C.cream}}>ACT 2A · EVERY BATCH</div>
      <div style={{position: 'absolute', left: 60, top: 112, display: 'flex', fontFamily: TYPE, fontSize: 22, color: C.buff}}>
        <div style={{width: 250}}>SECTION</div><div style={{width: 200}}>ASKED FOR</div><div>LANDED IN, EACH TAKE</div></div>
      {bs.map((b, i) => {
        const at = i * per;
        if (f < at) return null;
        const settle = f - at;
        return (
          <div key={b.run} style={{position: 'absolute', left: 60, top: 146 + i * 36, display: 'flex', fontFamily: TYPE, fontSize: 24, color: C.cream}}>
            <div style={{width: 250, color: C.buff}}>{SECTION[b.section] || b.section}</div>
            <div style={{width: 200}}>{b.asked}</div>
            {b.landed.map((l, j) => (
              <div key={j} style={{width: 196, background: '#111', marginRight: 8, padding: '0 8px', boxSizing: 'border-box'}}>
                {settle < 2 + j ? KEYS[Math.floor(random(`${b.run}${j}${f}`) * KEYS.length)] : l}</div>))}
          </div>);
      })}
      <div style={{position: 'absolute', left: 0, right: 0, top: 330, textAlign: 'center', opacity: stamp, transform: `scale(${1.25 - 0.25 * stamp}) rotate(-4deg)`}}>
        <span style={{fontFamily: HEAD, fontWeight: 700, fontSize: 76, color: C.cream, background: 'rgba(29,26,20,0.92)', padding: '10px 36px',
          border: `6px solid ${C.cream}`, whiteSpace: 'nowrap'}}>{bs.length} BATCHES · {k.takes} TAKES · {k.chosen ? `${k.chosen} CHOSEN` : 'NONE CHOSEN'}</span>
      </div>
      </Stage>
      <Cite dark>{k.cite} · {k.note}</Cite>
    </AbsoluteFill>
  );
};

// ---- S10: a period thermometer of the GTX 970's memory over its one finished run, climbing past the 3.5 GB line.
export const Thermometer = () => {
  const f = useCurrentFrame();
  const durationInFrames = useShotDuration();
  const m = facts.old_intro_memory;
  // Play the run up to its last reading at its peak plateau, then hold (the unload at the end isn't the point).
  const lastHigh = m.mib.reduce((a, v, i) => (v >= m.peak_mib * 0.95 ? i : a), 0);
  const p = ease(f, 0, durationInFrames * 0.8);
  const idx = Math.min(lastHigh, Math.floor(p * lastHigh));
  const v = m.mib[idx];
  const runS = (idx / (m.mib.length - 1)) * m.wall_s;
  const x = 560, top = 150, bot = 800, H = bot - top;
  const yOf = (mib) => bot - (mib / m.total_mib) * H;
  const ticks = [];
  for (let t = 0; t <= m.total_mib; t += 512) ticks.push(t);
  return (
    <AbsoluteFill style={{background: C.paper, ...BW}}>
      <Halftone />
      <svg style={{position: 'absolute', inset: 0}} width={1440} height={1080}>
        <rect x={x - 34} y={top - 40} width={68} height={H + 60} rx={34} fill={C.cream} stroke={C.ink} strokeWidth={6} />
        <circle cx={x} cy={bot + 60} r={64} fill={C.ink} stroke={C.ink} strokeWidth={6} />
        <rect x={x - 16} y={yOf(v)} width={32} height={bot - yOf(v) + 40} fill={C.ink} />
        {ticks.map((t) => (
          <g key={t}>
            <line x1={x - 70} x2={x - 40} y1={yOf(t)} y2={yOf(t)} stroke={C.ink} strokeWidth={t % 1024 === 0 ? 5 : 3} />
            {t % 1024 === 0 && <text x={x - 86} y={yOf(t) + 12} fontFamily={TYPE} fontSize={34} textAnchor="end" fill={C.ink}>{t / 1024} GB</text>}
          </g>))}
        <line x1={x - 90} x2={x + 90} y1={yOf(m.fast_mib)} y2={yOf(m.fast_mib)} stroke={C.red} strokeWidth={5} strokeDasharray="14 8" />
        <text x={x + 100} y={yOf(m.fast_mib) + 10} fontFamily={TYPE} fontSize={26} fill={C.ink}>{m.fast_mib / 1024} GB: FULL SPEED ENDS</text>
      </svg>
      <div style={{position: 'absolute', left: 820, top: 300, fontFamily: HEAD, fontWeight: 700, fontSize: 70, color: C.ink, lineHeight: 1.05}}>GTX 970<br />MEMORY<br />IN USE</div>
      <div style={{position: 'absolute', left: 820, top: 560, fontFamily: TYPE, fontSize: 54, color: C.ink, background: C.cream,
        border: `4px solid ${C.ink}`, padding: '6px 18px', fontVariantNumeric: 'tabular-nums'}}>{v.toLocaleString('en-US')} MiB</div>
      <div style={{position: 'absolute', left: 820, top: 660, fontFamily: TYPE, fontSize: 28, color: C.ink}}>
        of {m.total_mib.toLocaleString('en-US')} · run time {clock(runS)}</div>
      <Cite>{m.cite}</Cite>
    </AbsoluteFill>
  );
};

// ---- S08: memory chips stacking into a skyscraper with a server-rack crown; the caption waits on its source.
export const Skyscraper = () => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const durationInFrames = useShotDuration();
  const c = facts.claims.server_dram_share;
  const floors = 14, per = (durationInFrames * 0.7) / floors;
  const built = Math.min(floors, Math.floor(f / per) + 1);
  const crown = spring({frame: f - floors * per, fps, config: {damping: 14}});
  const w = 420, x0 = W / 2 - w / 2, fh = 46, base = 900;
  return (
    <AbsoluteFill style={{background: C.cream, ...BW}}>
      <Rays />
      <Halftone color="rgba(0,0,0,0.08)" />
      <svg style={{position: 'absolute', inset: 0}} width={W} height={1080}>
        <rect x={0} y={base} width={W} height={180} fill={C.ink} />
        {Array.from({length: built}, (_, i) => {
          const drop = i === built - 1 ? interpolate(f - i * per, [0, per * 0.6], [-260, 0], {extrapolateRight: 'clamp'}) : 0;
          const y = base - (i + 1) * fh + drop;
          const inset = i * 6;
          return (
            <g key={i}>
              <rect x={x0 + inset} y={y} width={w - 2 * inset} height={fh - 6} fill={C.buff} stroke={C.ink} strokeWidth={4} />
              {Array.from({length: 8}, (_, j) => (
                <rect key={j} x={x0 + inset + 16 + j * ((w - 2 * inset - 32) / 8)} y={y + 9} width={(w - 2 * inset - 32) / 8 - 10} height={fh - 24} fill={C.ink} />))}
              {Array.from({length: 12}, (_, j) => (
                <rect key={`p${j}`} x={x0 + inset + 20 + j * ((w - 2 * inset - 40) / 12)} y={y + fh - 10} width={6} height={6} fill={C.ink} />))}
            </g>);
        })}
        {crown > 0.01 && (() => {
          const cw = w - 2 * floors * 6 + 40, cx = W / 2 - cw / 2, cy = base - floors * fh - 150 * crown;
          return (
            <g opacity={crown}>
              <rect x={cx} y={cy} width={cw} height={150} fill={C.ink} />
              {Array.from({length: 5}, (_, j) => (
                <g key={j}>
                  <rect x={cx + 14} y={cy + 12 + j * 27} width={cw - 28} height={18} fill="#3a352b" />
                  <circle cx={cx + cw - 30} cy={cy + 21 + j * 27} r={5} fill={(Math.floor(f / 4) + j) % 3 ? C.cream : C.red} />
                </g>))}
              <line x1={W / 2} x2={W / 2} y1={cy} y2={cy - 90} stroke={C.ink} strokeWidth={8} />
            </g>);
        })()}
      </svg>
      <div style={{position: 'absolute', left: 70, top: 70, fontFamily: HEAD, fontWeight: 700, fontSize: 84, color: C.ink, lineHeight: 1}}>
        MEMORY<br />TO THE SKY</div>
      <div style={{position: 'absolute', right: 70, top: 300, width: 380, fontFamily: TYPE, fontSize: 30, color: C.ink, background: C.paper,
        border: `4px solid ${C.ink}`, padding: '14px 18px', opacity: ease(f, durationInFrames * 0.35, durationInFrames * 0.45)}}>
        {c.value != null ? <><b style={{fontSize: 56}}>{c.value}%</b><br />{c.label}</> : <>Server share of DRAM demand:<br /><b>SOURCE TO COME</b></>}
      </div>
      {c.value != null && c.cite && <Cite>{c.cite}</Cite>}
    </AbsoluteFill>
  );
};

// ---- S13: a giant question mark over a windowless building.
export const Question = () => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const drop = spring({frame: f - 4, fps, config: {damping: 9, mass: 0.8}});
  const sweep = interpolate(f, [0, 60], [-0.5, 0.4]);
  return (
    <AbsoluteFill style={{background: '#26231c', ...BW}}>
      <svg style={{position: 'absolute', inset: 0}} width={W} height={1080}>
        {[0, 1].map((i) => {
          const a = -Math.PI / 2 + sweep * (i ? -1 : 1) + (i ? 0.5 : -0.5), sx = SX + (i ? 1150 : 290), sy = 1080;
          return <path key={i} d={`M ${sx} ${sy} L ${sx + 1600 * Math.cos(a - 0.05)} ${sy + 1600 * Math.sin(a - 0.05)} L ${sx + 1600 * Math.cos(a + 0.05)} ${sy + 1600 * Math.sin(a + 0.05)} Z`} fill="rgba(243,234,211,0.13)" />;
        })}
        <rect x={0} y={900} width={W} height={180} fill={C.ink} />
        <rect x={SX + 250} y={600} width={940} height={300} fill={C.ink} stroke={C.buff} strokeWidth={4} />
        <rect x={SX + 250} y={570} width={940} height={36} fill={C.ink} stroke={C.buff} strokeWidth={4} />
        {Array.from({length: 9}, (_, i) => <rect key={i} x={SX + 300 + i * 100} y={540} width={50} height={30} fill={C.ink} stroke={C.buff} strokeWidth={3} />)}
        <rect x={SX + 670} y={820} width={100} height={80} fill="#111" stroke={C.buff} strokeWidth={3} />
        {Array.from({length: 40}, (_, i) => <circle key={`s${i}`} cx={random(`x${i}`) * W} cy={random(`y${i}`) * 480} r={random(`r${i}`) * 2 + 1} fill={C.cream} opacity={0.6} />)}
      </svg>
      <div style={{position: 'absolute', left: 0, right: 0, top: -40 + (1 - drop) * -700, textAlign: 'center', fontFamily: HEAD, fontWeight: 700,
        fontSize: 640, lineHeight: 1, color: C.cream, textShadow: `12px 12px 0 ${C.red}`}}>?</div>
      <div style={{position: 'absolute', left: 60, top: 40, fontFamily: HEAD, fontWeight: 700, fontSize: 60, color: C.cream, letterSpacing: '0.04em'}}>
        WHO'S IT SERVING?</div>
    </AbsoluteFill>
  );
};

// ---- S24: each box's time for the song it made, from the run folders, side by side.
export const TimeCard = () => {
  const f = useCurrentFrame();
  const durationInFrames = useShotDuration();
  const t = facts.box_times;
  const p = ease(f, 0, durationInFrames * 0.6);
  const Col = ({title, sub, made, time, per, at}) => (
    <div style={{width: 600, padding: '30px 36px', background: C.paper, border: `6px solid ${C.ink}`, opacity: ease(f, at, at + 6)}}>
      <div style={{fontFamily: HEAD, fontWeight: 700, fontSize: 64, color: C.ink}}>{title}</div>
      <div style={{fontFamily: TYPE, fontSize: 26, color: C.muted}}>{sub}</div>
      <div style={{fontFamily: TYPE, fontSize: 30, color: C.ink, marginTop: 24, minHeight: 84}}>{made}</div>
      <div style={{fontFamily: TYPE, fontSize: 30, color: C.ink, marginTop: 10}}>{time}</div>
      <div style={{fontFamily: HEAD, fontWeight: 700, fontSize: 120, color: C.ink, marginTop: 20, fontVariantNumeric: 'tabular-nums'}}>
        {(per * p).toFixed(per < 1 ? 2 : 1)} s</div>
      <div style={{fontFamily: TYPE, fontSize: 26, color: C.ink}}>of running per second of music</div>
    </div>
  );
  const n = t.new, o = t.old;
  return (
    <AbsoluteFill style={{background: C.cream, ...BW, flexDirection: 'row', alignItems: 'center', justifyContent: 'center', gap: 60}}>
      <Halftone />
      <Col title="OLD BOX" sub={`GTX 970 · ${o.model}`} made={`${o.made}: ${o.audio_s} s, ${o.takes} take`} time={`${clock(o.wall_s)} to make it`} per={o.per_audio_s} at={0} />
      <Col title="NEW BOX" sub={`RTX 5090 · ${n.model}`} made={`${n.made}: ${n.takes} takes of ${clock(Math.min(...n.audio_s))}–${clock(Math.max(...n.audio_s))}`}
        time={`${clock(n.score_wall_s)} writing ${n.scores} scores + ${clock(n.render_wall_s)} singing`} per={n.per_audio_s} at={4} />
      <Cite>{t.cite}</Cite>
    </AbsoluteFill>
  );
};

// ---- S26: a 32GB DDR5 kit, its historical low against today's price, as a poster chart (one series, no legend).
export const PriceChart = () => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const durationInFrames = useShotDuration();
  const k = facts.prices_today.ddr5_32gb_kit;
  const known = k.low != null && k.now != null;
  const base = 790, top = 250, H = base - top;   // labels end above the caption bar
  const scale = known ? H / k.now : 0;
  const lowH = ease(f, fps * 0.3, fps * 1.1) * (known ? k.low * scale : 0);
  const nowP = ease(f, fps * 1.4, durationInFrames * 0.55);
  const nowH = nowP * (known ? k.now * scale : 0);
  const ratio = known ? (k.now / k.low) : null;
  const asOf = new Date(`${k.as_of}T12:00:00`).toLocaleDateString('en-US', {month: 'short', day: 'numeric', year: 'numeric'});
  const Bar = ({x, h, label, value, show}) => (
    <>
      <div style={{position: 'absolute', left: x, top: base - h, width: 260, height: h, background: C.ink, borderRadius: '4px 4px 0 0'}} />
      <div style={{position: 'absolute', left: x, top: base + 16, width: 260, textAlign: 'center', fontFamily: TYPE, fontSize: 30, color: C.ink}}>{label}</div>
      {show && <div style={{position: 'absolute', left: x, top: base - h - 76, width: 260, textAlign: 'center', fontFamily: HEAD, fontWeight: 700, fontSize: 60, color: C.ink}}>{value}</div>}
    </>
  );
  return (
    <AbsoluteFill style={{background: C.cream, ...BW}}>
      <Halftone />
      <div style={{position: 'absolute', left: 70, top: 60, fontFamily: HEAD, fontWeight: 700, fontSize: 80, color: C.ink}}>{k.label.toUpperCase()}</div>
      <div style={{position: 'absolute', left: 0, right: 0, top: base, height: 6, background: C.ink}} />
      <Stage>
      <Bar x={300} h={lowH} label="ITS LOW" value={known ? money(k.low, 0) : 'PRICE TO COME'} show={lowH > 1 || !known} />
      <Bar x={760} h={nowH} label={`${asOf.toUpperCase()}`} value={known ? money(k.now * nowP, 0) : 'PRICE TO COME'} show={nowH > 1 || !known} />
      {known && (
        <div style={{position: 'absolute', left: 1060, top: 420, fontFamily: HEAD, fontWeight: 700, fontSize: 150, color: C.red,
          opacity: ease(f, durationInFrames * 0.58, durationInFrames * 0.66), transform: 'rotate(-8deg)'}}>{ratio.toFixed(1)}×</div>)}
      </Stage>
      <Cite>Source: {k.cite || 'a price tracker'}, {asOf}</Cite>
    </AbsoluteFill>
  );
};

// ---- S27: a desk calendar flipping year by year to the lyric's year, the source tagged in the corner.
export const Calendar = () => {
  const f = useCurrentFrame();
  const durationInFrames = useShotDuration();
  const c = facts.claims.shortage_until;
  const years = [];
  for (let y = c.from_year; y <= c.year; y++) years.push(y);
  const per = (durationInFrames * 0.75) / years.length;
  const i = Math.min(years.length - 1, Math.floor(f / per));
  const flip = i < years.length - 1 ? ease(f - i * per, per * 0.6, per) : 0;
  const Page = ({year, style}) => (
    <div style={{position: 'absolute', left: 420, top: 220, width: 600, height: 560, background: C.paper, border: `6px solid ${C.ink}`,
      display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', ...style}}>
      <div style={{fontFamily: TYPE, fontSize: 40, color: C.ink, letterSpacing: '0.2em'}}>JANUARY</div>
      <div style={{fontFamily: HEAD, fontWeight: 700, fontSize: 250, color: C.ink, lineHeight: 1}}>{year}</div>
    </div>
  );
  return (
    <AbsoluteFill style={{background: C.cream, ...BW}}>
      <Halftone />
      <Stage>
      <div style={{position: 'absolute', left: 400, top: 180, width: 640, height: 40, background: C.ink, borderRadius: 8}} />
      {i + 1 < years.length && <Page year={years[i + 1]} />}
      <Page year={years[i]} style={{transformOrigin: '50% 0%', transform: `perspective(1400px) rotateX(${flip * 100}deg)`, opacity: 1 - flip * 0.3}} />
      </Stage>
      <div style={{position: 'absolute', right: 40, top: 22, fontFamily: TYPE, fontSize: 24, color: C.ink, background: C.paper,
        border: `2px solid ${C.ink}`, padding: '4px 12px'}}>{c.source ? `Source: ${c.cite || c.source}` : 'SOURCE TO COME'}</div>
    </AbsoluteFill>
  );
};

// ---- S27c: the real score as a period sheet-music cover that opens to its first verse, chord symbols and all.
export const SheetMusic = () => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const s = facts.score;
  const bars = voiceBars(s.abc, 'Vocal').filter((b) => b.section === 'verse').slice(0, 16);
  const open = ease(f, fps * 1.0, fps * 1.6);
  return (
    <AbsoluteFill style={{background: '#2b261d', ...BW}}>
      <Stage>
      {/* The first page, under the cover. */}
      <div style={{position: 'absolute', left: 170, top: 40, width: 1100, height: 1000, background: C.paper, boxShadow: '0 10px 30px rgba(0,0,0,0.5)'}}>
        <div style={{textAlign: 'center', fontFamily: HEAD, fontWeight: 700, fontSize: 52, color: C.ink, marginTop: 30}}>RATION YOUR RAM</div>
        <div style={{textAlign: 'center', fontFamily: TYPE, fontSize: 22, color: C.ink}}>Verse · ♩ = {(header(s.abc, 'Q') || '').split('=')[1]}</div>
        <div style={{position: 'absolute', left: 50, top: 130}}>
          <Staff bars={bars} width={1000} perSystem={4} sp={15} meter={header(s.abc, 'M')} unit={Number((header(s.abc, 'L') || '1/16').split('/')[1])} ink={C.ink} chordFont={TYPE} />
        </div>
      </div>
      {/* The cover, opening like a book. */}
      <div style={{position: 'absolute', left: 170, top: 40, width: 1100, height: 1000, transformOrigin: '0% 50%',
        transform: `perspective(2400px) rotateY(${-open * 105}deg)`, opacity: open > 0.98 ? 0 : 1, background: C.buff,
        border: `10px double ${C.ink}`, overflow: 'hidden'}}>
        <Rays color="rgba(0,0,0,0.10)" cx={550} cy={1100} />
        <div style={{position: 'absolute', left: 0, right: 0, top: 90, textAlign: 'center', fontFamily: HEAD, fontWeight: 700, fontSize: 150, color: C.ink, lineHeight: 0.95}}>
          RATION<br />YOUR RAM</div>
        <div style={{position: 'absolute', left: 0, right: 0, top: 430, textAlign: 'center', fontFamily: TYPE, fontSize: 34, color: C.ink}}>A Public Service Message</div>
        <div style={{position: 'absolute', left: 0, right: 0, top: 520, textAlign: 'center', fontFamily: TYPE, fontSize: 28, color: C.ink}}>
          Music written down by YuE2 · score 1, version A</div>
        <div style={{position: 'absolute', left: 60, top: 700, fontFamily: HEAD, fontWeight: 500, fontSize: 34, color: C.ink}}>HOME FRONT MUSIC CO.</div>
        <div style={{position: 'absolute', right: 60, top: 690, fontFamily: HEAD, fontWeight: 700, fontSize: 40, color: C.ink, background: C.buff, border: `4px solid ${C.ink}`, padding: '2px 14px'}}>
          PRICE {s.bytes.toLocaleString('en-US')} BYTES</div>
      </div>
      </Stage>
      <Cite dark>{s.cite}</Cite>
    </AbsoluteFill>
  );
};

// ---- S40: the tag's two price cards (what each box costs to build today), and the tag's numbers typed as they're
// spoken: the new box's watts, the price date and the shortage date (the tag without Act 3, production log 98). In
// colour since Technicolor holds to the end (brief rev 86).
export const TagCards = ({shot}) => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const now = shot.start + f / fps;
  const b = facts.prices_today.builds, w = facts.tag_watts;
  const caps = timeline.captions.filter((c) => c.section === 'vo_tag');
  // caps[1] carries two of the numbers ("…Prices as of [DATE]. Supplies limited. Supplies have been limited since
  // [SINCE]."): the price date types at its start, the shortage date halfway through.
  const half = caps[1] && {start: (caps[1].start + caps[1].end) / 2, end: caps[1].end};
  const lines = [
    [caps[0], `ONE WELL-FED MACHINE: ${Math.round(w.new_w)} W`],
    // the price date as the mix's tag says it: config/song.toml's DATE ("November twenty twenty-six", production log
    // 138) once the chosen take says it, else the older day-dated take's date
    [caps[1], `PRICES AS OF ${facts.tag_date?.shown && caps[1]?.text.toLowerCase().includes(facts.tag_date.spoken.toLowerCase()) ? facts.tag_date.shown
      : new Date(`${facts.prices_today.as_of}T12:00:00`).toLocaleDateString('en-US', {month: 'short', day: 'numeric'}).toUpperCase()}`],
    [half, `SUPPLIES LIMITED SINCE ${facts.tag_since.shown}`],
    [caps[2], 'PLEASE DO NOT HOARD.'],
  ];
  const Card = ({c, at}) => (
    <div style={{width: 560, height: 460, background: T.paper, border: `6px solid ${T.ink}`, padding: '26px 30px', opacity: ease(f, at, at + 8),
      position: 'relative'}}>
      <div style={{fontFamily: TYPE, fontSize: 26, color: T.teal}}>TO BUILD TODAY</div>
      <div style={{fontFamily: HEAD, fontWeight: 700, fontSize: 70, color: T.ink}}>{c.label}</div>
      <div style={{fontFamily: HEAD, fontWeight: 700, fontSize: c.total != null ? 110 : 64, color: T.red, marginTop: 12}}>
        {c.total != null ? money(c.total, 0) : 'PRICE TO COME'}</div>
      {/* a list that isn't the box's own parts says so (the old box: user, Nov 27, "a representation only"; production log 140) */}
      {c.total != null && c.screen_note && <div style={{position: 'absolute', left: 30, right: 30, bottom: 52, fontFamily: TYPE, fontSize: 20, lineHeight: 1.25, color: T.ink}}>{c.screen_note.toUpperCase()}.</div>}
      {c.total != null && c.cite && <div style={{position: 'absolute', left: 30, bottom: 18, fontFamily: TYPE, fontSize: 22, color: T.ink}}>SOURCE: {c.cite.toUpperCase()}</div>}
    </div>
  );
  return (
    <AbsoluteFill style={{background: T.cream}}>
      <Halftone color="rgba(34,22,14,0.08)" />
      <Stage>
      <div style={{position: 'absolute', left: 80, top: 70, display: 'flex', gap: 60}}>
        <Card c={b.new} at={0} /><Card c={b.old} at={6} />
      </div>
      <div style={{position: 'absolute', left: 80, top: 570, fontFamily: TYPE, fontSize: 40, color: T.ink, lineHeight: 1.6}}>
        {lines.map(([cap, text], i) => {
          if (!cap || now < cap.start) return null;
          const n = Math.floor(interpolate(now, [cap.start, Math.min(cap.end, cap.start + 1.6)], [0, text.length], {extrapolateRight: 'clamp'}));
          return <div key={i}>{text.slice(0, n)}{n < text.length ? '▌' : ''}</div>;
        })}
      </div>
      </Stage>
      <Cite>{w.cite}</Cite>
    </AbsoluteFill>
  );
};
