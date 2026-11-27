import {AbsoluteFill, Img, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {ShotDuration, useShotDuration} from '../shot.js';
import {C, HEAD, Halftone, Stage, T, TYPE, W, money} from '../theme.js';
import facts from '../data/facts.json';
import receipt from '../data/receipt.json';
import {Calendar, KeyBoard, PriceChart, Question, SheetMusic, Skyscraper, TagCards} from './Scenes2.jsx';
import {BatchThenTime, EndCard, ReviewApprove, ReviewScroll, TerminalThermo} from './Scenes3.jsx';

// G scenes, each filling the 16:9 picture (1920 x 1080; laid out on the centred Stage, theme.js). Every number comes from facts.json (scripts/build_facts.py) or
// receipt.json (scripts/receipt_render.mjs); nothing is typed in here. Production log 71.

const ease = (f, a, b) => interpolate(f, [a, b], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
// A short citation in the top-right corner, clear of the caption bar; the full source is in facts.json.
const Source = ({children, dark}) => (
  <div style={{position: 'absolute', right: 36, top: 22, fontFamily: TYPE, fontSize: 21, color: dark ? C.buff : C.muted,
    maxWidth: 760, textAlign: 'right'}}>{children}</div>
);

// ---- S16 / S36: the GTX 970's memory as a bar. "tar": the last 0.5 GB drips black. "full": whole and steady.
export const MemoryBar = ({mode = 'tar'}) => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const g = facts.gtx970;
  const BW = 1100, x0 = 170, y0 = 470, H = 150;
  const fastW = (g.fast_gb / g.total_gb) * BW, slowW = (g.slow_gb / g.total_gb) * BW;
  const grow = ease(f, 0, fps * 0.8);
  const drip = mode === 'tar' ? ease(f, fps * 0.9, fps * 3.4) : 0;
  return (
    <AbsoluteFill style={{background: C.paper, filter: 'grayscale(1)'}}>
      <Halftone />
      <Stage>
      <div style={{position: 'absolute', left: x0, top: 200, fontFamily: HEAD, fontWeight: 700, fontSize: 96, color: C.ink}}>
        GTX 970 · {g.total_gb} GB</div>
      <div style={{position: 'absolute', left: x0, top: 320, fontFamily: TYPE, fontSize: 34, color: C.ink}}>
        {mode === 'tar' ? `${g.fast_gb} GB at full speed, ${g.slow_gb} GB slow as tar` : `${g.fast_gb} + ${g.slow_gb} GB, all of it at work`}</div>
      <div style={{position: 'absolute', left: x0, top: y0, width: BW, height: H, border: `6px solid ${C.ink}`}} />
      <div style={{position: 'absolute', left: x0 + 6, top: y0 + 6, width: (fastW - 6) * grow, height: H - 12, background: C.cream,
        borderRight: `4px solid ${C.ink}`}} />
      <div style={{position: 'absolute', left: x0 + fastW, top: y0 + 6, width: (slowW - 6) * (mode === 'tar' ? ease(f, fps * 0.6, fps * 1.4) : grow),
        height: H - 12, background: mode === 'tar' ? C.ink : C.cream}} />
      {mode === 'tar' && [0.15, 0.45, 0.75].map((p, i) => (
        <div key={i} style={{position: 'absolute', left: x0 + fastW + slowW * p - 10, top: y0 + H - 6, width: 20,
          height: 40 + 160 * drip * (1 - i * 0.22), background: C.ink, borderRadius: '0 0 12px 12px'}} />))}
      <div style={{position: 'absolute', left: x0, top: y0 + H + 18, fontFamily: TYPE, fontSize: 28}}>0</div>
      <div style={{position: 'absolute', left: x0 + fastW - 130, top: y0 - 46, fontFamily: TYPE, fontSize: 28}}>{g.fast_gb} GB</div>
      <div style={{position: 'absolute', left: x0 + BW - 70, top: y0 - 46, fontFamily: TYPE, fontSize: 28}}>{g.total_gb} GB</div>
      </Stage>
      <Source>{g.cite}</Source>
    </AbsoluteFill>
  );
};

// ---- S38's insert, on "I've got plenty": S16's bar again, for the 5090, filled to the song render's logged peak and
// mostly empty. In colour (Act 2's palette), since Technicolor holds to the end (brief rev 86).
export const NewBoxBar = () => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const nb = facts.newbox_memory;
  const BW = 1100, x0 = 170, y0 = 470, H = 150;
  const usedGb = nb.song_peak_mib / 1024;
  const usedW = (usedGb / nb.vram_gb) * BW;
  const grow = ease(f, 0, fps * 0.6);
  return (
    <AbsoluteFill style={{background: T.paper}}>
      <Halftone color="rgba(34,22,14,0.08)" />
      <Stage>
      <div style={{position: 'absolute', left: x0, top: 200, fontFamily: HEAD, fontWeight: 700, fontSize: 96, color: T.ink}}>
        RTX 5090 · {nb.vram_gb} GB</div>
      <div style={{position: 'absolute', left: x0, top: 320, fontFamily: TYPE, fontSize: 34, color: T.ink}}>
        {usedGb.toFixed(1)} GB at the song's peak. Plenty left.</div>
      <div style={{position: 'absolute', left: x0, top: y0, width: BW, height: H, border: `6px solid ${T.ink}`, background: T.cream}} />
      <div style={{position: 'absolute', left: x0 + 6, top: y0 + 6, width: Math.max(0, usedW - 6) * grow, height: H - 12, background: T.red,
        borderRight: `4px solid ${T.ink}`}} />
      <div style={{position: 'absolute', left: x0, top: y0 + H + 18, fontFamily: TYPE, fontSize: 28, color: T.ink}}>0</div>
      <div style={{position: 'absolute', left: x0 + usedW - 120, top: y0 - 46, fontFamily: TYPE, fontSize: 28, color: T.ink}}>{usedGb.toFixed(1)} GB</div>
      <div style={{position: 'absolute', left: x0 + BW - 90, top: y0 - 46, fontFamily: TYPE, fontSize: 28, color: T.ink}}>{nb.vram_gb} GB</div>
      </Stage>
      <Source>{nb.bar_cite}</Source>
    </AbsoluteFill>
  );
};

// ---- S18a: the ration card for the new tune: YuE2's stated requirement against the 970's real spec.
export const RationCard = () => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const r = facts.yue2_requirement, g = facts.gtx970;
  const stamp = spring({frame: f - fps * 3.2, fps, config: {damping: 12}});
  const Row = ({k, need, have, at}) => (
    <div style={{display: 'flex', fontFamily: TYPE, fontSize: 40, padding: '18px 0', borderBottom: `3px dashed ${C.ink}`,
      opacity: ease(f, at, at + 8)}}>
      <div style={{width: 300, fontWeight: 700}}>{k}</div>
      <div style={{width: 420}}>{need}</div>
      <div style={{width: 360}}>{have}</div>
    </div>
  );
  return (
    <AbsoluteFill style={{background: '#2b261d', filter: 'grayscale(1)', alignItems: 'center', justifyContent: 'center'}}>
      <div style={{position: 'relative', width: 1180, height: 780, background: C.buff, border: `8px double ${C.ink}`, padding: '44px 60px'}}>
        <Halftone color="rgba(0,0,0,0.08)" />
        <div style={{fontFamily: HEAD, fontWeight: 700, fontSize: 76, letterSpacing: '0.04em'}}>RATION CARD · THE NEW TUNE</div>
        <div style={{fontFamily: TYPE, fontSize: 30, marginTop: 6}}>Issued to every machine that would sing it</div>
        <div style={{display: 'flex', fontFamily: TYPE, fontSize: 28, marginTop: 40, color: C.muted}}>
          <div style={{width: 300}}>ITEM</div><div style={{width: 420}}>REQUIRED</div><div style={{width: 360}}>GTX 970 HAS</div></div>
        <Row k="GPU memory" need={`${r.vram_gb} GB or more`} have={`${g.total_gb} GB`} at={fps * 0.6} />
        <Row k="Number format" need={r.needs} have={`none (compute ${g.compute_capability})`} at={fps * 1.4} />
        <div style={{fontFamily: TYPE, fontSize: 24, marginTop: 28}}>“{r.quote}.” YuE2’s own README.</div>
        <div style={{position: 'absolute', right: 70, bottom: 70, transform: `rotate(-9deg) scale(${0.6 + 0.4 * stamp})`, opacity: stamp,
          color: C.red, border: `7px solid ${C.red}`, fontFamily: HEAD, fontWeight: 700, fontSize: 62, padding: '4px 22px',
          letterSpacing: '0.08em'}}>NOT ELIGIBLE</div>
      </div>
      <Source dark>{r.cite}</Source>
    </AbsoluteFill>
  );
};

// ---- S29: the real receipt, redacted, with the date and the 5090, RAM and SSD lines marked in turn.
export const Receipt = () => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const durationInFrames = useShotDuration();
  const k = 820 / receipt.clip.height;   // CSS px of the receipt -> px here: 820 px tall, clear of the caption bar
  const h = receipt.clip.height * k;
  const push = interpolate(f, [0, durationInFrames], [1, 1.08]);
  const marks = [['date', receipt.date.box, 0.08], ...Object.entries(receipt.rows).map(([key, r], j) => [key, r.box, 0.3 + 0.2 * j])];
  return (
    <AbsoluteFill style={{background: T.cream}}>
      <Halftone color="rgba(120,60,20,0.10)" />
      <div style={{position: 'absolute', left: (W - receipt.clip.width * k) / 2, top: 70, width: receipt.clip.width * k, height: h,
        transform: `scale(${push}) rotate(-0.8deg)`,
        transformOrigin: '50% 40%', boxShadow: '0 18px 40px rgba(60,30,10,0.35)', background: '#fff'}}>
        <Img src={staticFile('gen/receipt_redacted.png')} style={{width: receipt.clip.width * k, height: h, filter: 'sepia(0.25) saturate(0.85)'}} />
        {marks.map(([key, b, at]) => {
          const p = ease(f, durationInFrames * at, durationInFrames * at + fps * 0.35);
          return (<div key={key} style={{position: 'absolute', left: (b.x - 6) * k, top: (b.y - 4) * k, width: (b.w + 12) * k * p,
            height: (b.h + 8) * k, border: `4px solid ${T.red}`, borderRadius: 10, opacity: p}} />);
        })}
      </div>
      <div style={{position: 'absolute', right: 40, top: 22, fontFamily: TYPE, fontSize: 24, color: T.ink, background: T.paper,
        padding: '4px 12px', border: `2px solid ${T.ink}`}}>REAL RECEIPT · REDACTED</div>
    </AbsoluteFill>
  );
};

// ---- S31: each receipt line against today's lowest price.
export const PriceCard = () => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const lines = facts.receipt.lines, today = facts.prices_today.today;
  const fmtToday = (t) => (t.low != null ? `${money(t.low, 0)}–${money(t.high, 0)}` : money(t.value, t.value % 1 ? 2 : 0));
  const ratio = (paid, t) => (t.low != null ? `${(t.low / paid).toFixed(1)}–${(t.high / paid).toFixed(1)}×` : `${(t.value / paid).toFixed(1)}×`);
  const [m, d, y] = facts.receipt.date.split('/');
  const paidOn = new Date(`${y}-${m}-${d}T12:00:00`).toLocaleDateString('en-US', {month: 'short', day: 'numeric', year: 'numeric'});
  const asOf = new Date(`${facts.prices_today.as_of}T12:00:00`).toLocaleDateString('en-US', {month: 'short', day: 'numeric', year: 'numeric'});
  return (
    <AbsoluteFill style={{background: T.paper}}>
      <Halftone color="rgba(160,70,30,0.10)" />
      <Stage style={{padding: '70px 80px'}}>
      <div style={{fontFamily: HEAD, fontWeight: 700, fontSize: 88, color: T.ink, letterSpacing: '0.03em'}}>WORTH MORE NOW</div>
      <div style={{display: 'flex', fontFamily: TYPE, fontSize: 28, color: T.ink, marginTop: 30, borderBottom: `4px solid ${T.ink}`, paddingBottom: 10}}>
        <div style={{width: 420}}>ITEM</div><div style={{width: 280, textAlign: 'right'}}>PAID<br />{paidOn.toUpperCase()}</div>
        <div style={{width: 360, textAlign: 'right'}}>LOWEST<br />{asOf.toUpperCase()}</div><div style={{width: 180, textAlign: 'right'}}><br />×</div></div>
      {Object.entries(lines).map(([key, l], j) => {
        const t = today[key], p = ease(f, fps * (0.5 + 0.9 * j), fps * (0.5 + 0.9 * j) + 10);
        return (
          <div key={key} style={{display: 'flex', alignItems: 'baseline', fontFamily: TYPE, fontSize: 44, color: T.ink, padding: '26px 0',
            borderBottom: `2px dashed ${T.ink}`, opacity: p, transform: `translateX(${(1 - p) * -40}px)`}}>
            <div style={{width: 420, fontFamily: HEAD, fontWeight: 500, fontSize: 50}}>{l.label}</div>
            <div style={{width: 280, textAlign: 'right'}}>{money(l.paid)}</div>
            <div style={{width: 360, textAlign: 'right', color: T.red, fontWeight: 700}}>{t.approx ? '≈' : ''}{fmtToday(t)}</div>
            <div style={{width: 180, textAlign: 'right'}}>{ratio(l.paid, t)}</div>
          </div>);
      })}
      {/* under the table, clear of the burned caption (it names the sources: production log 139) */}
      <div style={{marginTop: 22, fontFamily: TYPE, fontSize: 22, lineHeight: 1.4, color: T.ink, maxWidth: 1260}}>
        Paid: the receipt. Lowest prices as of {asOf}: {Object.entries(lines).map(([key, l]) => `${l.label}, ${today[key].cite}`).join('; ')}.</div>
      </Stage>
    </AbsoluteFill>
  );
};

export const SCENES = {
  S16: () => <MemoryBar mode="tar" />,
  S18a: RationCard,
  S08: Skyscraper,
  S10: TerminalThermo,
  S13: Question,
  // S24: BatchThenTime, superseded Nov 27 by the terminal alone (Animatic.jsx TERMINAL_SHOTS)
  S27a: ReviewScroll,
  S27d: ReviewApprove,   // the real review page: the approved score, then the chosen take (user, Nov 27)
  END: EndCard,
  S26: PriceChart,
  S27: Calendar,
  S27b: KeyBoard,
  S27c: SheetMusic,
  S40: TagCards,
  S29: Receipt,
  S31: PriceCard,
  S36: () => <MemoryBar mode="full" />,
  S38i: NewBoxBar,   // an insert in S38 (timeline insert_windows), not a shot of its own
};
