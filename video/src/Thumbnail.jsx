import {AbsoluteFill} from 'remotion';
import {Animatic} from './Animatic.jsx';
import {Bare} from './Bare.jsx';
import facts from './data/facts.json';
import timeline from './data/timeline.json';
import {C, HEAD, TYPE} from './theme.js';

// Thumbnail options for upload (1280 x 720; production log 166; user, Nov 28: "Give me clickbait-adjacent options for
// titles and thumbnails, noting that the release will be on or before Cyber Monday"). Every number is from facts.json:
// the receipt, and the prices read on Nov 27, 2026 (Black Friday). A and D show the video's own frames (the master,
// without labels or captions); B and C draw the numbers large, in the film's palette and type.
const BARE = {labels: false, strip: false, captions: false, stamps: false, audio: false};   // a stamp would be cut at the edge
const money = (v) => `$${Math.round(v).toLocaleString('en-US')}`;

// a frame of the master, cropped: the 4:3 frame at `scale`, its point (cx, cy) at the box's centre. The thumbnail
// compositions run as long as the master and are rendered at the frame each option names (THUMB_FRAME), so the
// animatic plays to that frame as it does in the video (Remotion's <Freeze> left its shots on frame 0).
const Frame = ({w, h, scale, cx = 720, cy = 540}) => (
  <div style={{position: 'absolute', left: 0, top: 0, width: w, height: h, overflow: 'hidden'}}>
    <div style={{position: 'absolute', left: w / 2 - cx * scale, top: h / 2 - cy * scale, width: 1440, height: 1080,
      transformOrigin: '0 0', transform: `scale(${scale})`}}>
      <Bare.Provider value={BARE}><Animatic timeline={timeline} /></Bare.Provider>
    </div>
  </div>
);
const Grain = () => (
  <AbsoluteFill style={{pointerEvents: 'none', boxShadow: 'inset 0 0 160px rgba(0,0,0,0.55)'}} />
);
const Tag = ({children, color = C.red, style}) => (
  <div style={{display: 'inline-block', fontFamily: HEAD, fontWeight: 700, fontSize: 34, letterSpacing: '0.08em',
    color: C.cream, background: color, padding: '4px 16px', transform: 'rotate(-3deg)', ...style}}>{children}</div>
);

// A: the newspaper (S11's first frames) and the line under it, set like a headline
const ThumbA = () => (
  <AbsoluteFill style={{background: C.ink}}>
    <div style={{position: 'absolute', left: 0, top: 0, width: 640, height: 720}}>
      <Frame w={640} h={720} scale={0.7} cx={700} cy={440} />
    </div>
    <div style={{position: 'absolute', left: 676, top: 70, width: 580, color: C.cream}}>
      <Tag>PUBLIC SERVICE MESSAGE</Tag>
      <div style={{fontFamily: HEAD, fontWeight: 700, fontSize: 132, lineHeight: 0.95, marginTop: 30}}>RAM IS</div>
      <div style={{fontFamily: HEAD, fontWeight: 700, fontSize: 132, lineHeight: 0.95, color: C.red}}>RATIONED</div>
      <div style={{fontFamily: HEAD, fontWeight: 700, fontSize: 132, lineHeight: 0.95}}>NOW</div>
      <div style={{fontFamily: TYPE, fontSize: 28, marginTop: 26, color: C.buff}}>close your tabs, citizen</div>
    </div>
    <Grain />
  </AbsoluteFill>
);

// B: the 32GB kit, its lowest price against the Black Friday price, as two bars
const ThumbB = () => {
  const k = facts.prices_today.ddr5_32gb_kit, x = (k.now / k.low).toFixed(1);
  const H = 470, hLow = H * k.low / k.now;
  return (
    <AbsoluteFill style={{background: C.paper, color: C.ink}}>
      <div style={{position: 'absolute', left: 70, top: 56}}><Tag>BLACK FRIDAY PRICE</Tag></div>
      <div style={{position: 'absolute', left: 70, top: 130, fontFamily: HEAD, fontWeight: 700, fontSize: 132, lineHeight: 0.95}}>
        RAM:<br /><span style={{color: C.red}}>{x}×</span><br />ITS LOW</div>
      <div style={{position: 'absolute', left: 70, bottom: 44, fontFamily: TYPE, fontSize: 22, lineHeight: 1.35, color: C.muted}}>
        32GB DDR5-6000 kit<br />Tom's Hardware, Nov 27, 2026</div>
      {[[k.low, hLow, 'ITS LOW', C.ink], [k.now, H, 'NOV 27', C.red]].map(([v, h, lab, col], i) => (
        <div key={i} style={{position: 'absolute', left: 640 + i * 300, bottom: 110, width: 220, height: h, background: col}}>
          <div style={{position: 'absolute', top: -96, width: 220, textAlign: 'center', fontFamily: HEAD, fontWeight: 700, fontSize: 84}}>{money(v)}</div>
          <div style={{position: 'absolute', bottom: -52, width: 220, textAlign: 'center', fontFamily: TYPE, fontSize: 30}}>{lab}</div>
        </div>))}
      <div style={{position: 'absolute', left: 600, right: 50, bottom: 108, height: 4, background: C.ink}} />
      <Grain />
    </AbsoluteFill>
  );
};

// C: the RTX 5090, paid against today
const ThumbC = () => {
  const paid = facts.receipt.lines.rtx5090.paid, now = facts.prices_today.today.rtx5090.value;
  return (
    <AbsoluteFill style={{background: C.ink, color: C.cream}}>
      <div style={{position: 'absolute', left: 70, top: 60}}><Tag>RTX 5090</Tag></div>
      <div style={{position: 'absolute', left: 70, top: 140, fontFamily: HEAD, fontWeight: 700, fontSize: 120, lineHeight: 1}}>
        WORTH MORE<br />THAN I PAID</div>
      <div style={{position: 'absolute', left: 70, top: 420, display: 'flex', alignItems: 'baseline', gap: 36, fontFamily: HEAD, fontWeight: 700}}>
        <span style={{fontSize: 130, color: C.buff, textDecoration: 'line-through', textDecorationThickness: 10}}>{money(paid)}</span>
        <span style={{fontSize: 90, color: C.buff}}>→</span>
        <span style={{fontSize: 170, color: C.red}}>{money(now)}</span>
      </div>
      <div style={{position: 'absolute', left: 70, bottom: 40, fontFamily: TYPE, fontSize: 24, color: C.buff}}>
        paid Aug 2025 · lowest price Nov 27, 2026 (PCPartPicker)</div>
      <Grain />
    </AbsoluteFill>
  );
};

// D: the full ration book (S11) and the title
const ThumbD = () => (
  <AbsoluteFill style={{background: C.ink}}>
    <Frame w={1280} h={720} scale={1.25} cx={820} cy={520} />
    <div style={{position: 'absolute', left: 0, top: 0, width: 640, height: 720,
      background: 'linear-gradient(90deg, rgba(29,26,20,0.96) 0%, rgba(29,26,20,0.88) 70%, rgba(29,26,20,0) 100%)'}} />
    <div style={{position: 'absolute', left: 60, top: 110, color: C.cream}}>
      <div style={{fontFamily: HEAD, fontWeight: 700, fontSize: 160, lineHeight: 0.92}}>RATION<br />YOUR<br /><span style={{color: C.red}}>RAM</span></div>
      <div style={{fontFamily: TYPE, fontSize: 28, marginTop: 24, color: C.buff, lineHeight: 1.3}}>a 1940s jingle<br />for the RAM shortage</div>
    </div>
    <Grain />
  </AbsoluteFill>
);

export const THUMBS = {A: ThumbA, B: ThumbB, C: ThumbC, D: ThumbD};
// the master frame each option is rendered at (A: the newspaper over S11's first frames; D: the full ration book)
export const THUMB_FRAME = {A: 720, B: 0, C: 0, D: 768};
