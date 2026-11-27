import {AbsoluteFill, useCurrentFrame} from 'remotion';
import {C, HEAD, Halftone, TYPE, money} from '../theme.js';
import facts from '../data/facts.json';
import kepler from '../data/kepler.json';

// Printable props for the camera shots (user: "also make the props"), US Letter at 300 dpi, in the brief's poster
// style (cream, black, ration-book buff, one red; condensed sans and typewriter; halftone and strong diagonals).
// Invented issuer and paper names only; no real agency, seal or slogan credit. Wording is the song's or the brief's.
// The ration book's stamps add up to the GTX 970's memory as facts.json has it (docs/setup.md).
export const LETTER = {width: 2550, height: 3300};
export const LETTER_LAND = {width: 3300, height: 2550};
const ISSUER = "HOME BUILDERS' MEMORY BOARD";

const Rays = ({cx, cy, n = 18, color = C.red, len = 4000}) => (
  <svg style={{position: 'absolute', inset: 0}} width="100%" height="100%">
    {Array.from({length: n}, (_, i) => {
      const a0 = (i / n) * Math.PI * 2, a1 = a0 + Math.PI / n;
      return <path key={i} d={`M ${cx} ${cy} L ${cx + len * Math.cos(a0)} ${cy + len * Math.sin(a0)} L ${cx + len * Math.cos(a1)} ${cy + len * Math.sin(a1)} Z`} fill={color} />;
    })}
  </svg>
);
const Footer = ({children = ISSUER, dark}) => (
  <div style={{position: 'absolute', left: 0, right: 0, bottom: 110, textAlign: 'center', fontFamily: TYPE, fontWeight: 700,
    fontSize: 54, letterSpacing: '0.12em', color: dark ? C.cream : C.ink}}>{children}</div>
);
const Border = ({color = C.ink, inset = 70, w = 22}) => (
  <div style={{position: 'absolute', inset, border: `${w}px solid ${color}`}} />
);

// A memory stick (DIMM), drawn flat as a real one is built (user, Nov 27: "the RAM sticks don't look quite right (pins
// in air, etc.)"). The board runs to its bottom edge, where the gold contacts are pads printed on it, flush with the
// edge. The key notch is a slot cut up into that edge, off-centre as on DDR4, and the contacts stop either side of
// it. The bottom corners are chamfered, and each end has a round notch for the slot's retention clip. Before, the
// contacts hung below the board in the air, ran straight across the notch, and the notch was a tab sticking out.
const Dimm = ({w = 1800, h = 420, chips = 8}) => {
  const ch = Math.round(h * 0.15);            // contact height
  const nx = w * 0.58, nw = w * 0.022, nd = ch * 0.62;   // key notch: centre, width, depth up from the edge
  const cr = h * 0.075, cy = h * 0.6;          // retention notches at the ends: radius, centre height
  const cf = h * 0.035;                        // bottom-corner chamfer
  const board = [
    `M 0 0 H ${w} V ${cy - cr} A ${cr} ${cr} 0 0 0 ${w} ${cy + cr} V ${h - cf} L ${w - cf} ${h}`,
    `H ${nx + nw / 2} V ${h - nd + nw / 2} A ${nw / 2} ${nw / 2} 0 0 0 ${nx - nw / 2} ${h - nd + nw / 2} V ${h}`,
    `H ${cf} L 0 ${h - cf} V ${cy + cr} A ${cr} ${cr} 0 0 0 0 ${cy - cr} Z`].join(' ');
  // Contacts: one pitch along the edge, from just inside the chamfers, skipping the pads the notch would cut.
  const n = 64, x0 = cf + w * 0.012, x1 = w - cf - w * 0.012, pitch = (x1 - x0) / n, pad = pitch * 0.62;
  const pads = Array.from({length: n}, (_, i) => x0 + i * pitch + (pitch - pad) / 2)
    .filter((x) => x + pad < nx - nw / 2 - pitch * 0.3 || x > nx + nw / 2 + pitch * 0.3);
  const top = h * 0.14, chipH = h - ch - top - h * 0.12, gap = w * 0.02;
  const cw = (w - 2 * w * 0.04 - (chips - 1) * gap) / chips;
  return (
    <svg width={w} height={h} viewBox={`0 0 ${w} ${h}`}>
      <path d={board} fill={C.ink} />
      {Array.from({length: chips}, (_, i) => (
        <rect key={i} x={w * 0.04 + i * (cw + gap)} y={top} width={cw} height={chipH} fill="#3b362d" stroke={C.cream} strokeWidth={6} />))}
      {pads.map((x, i) => <rect key={i} x={x} y={h - ch} width={pad} height={ch} fill={C.buff} />)}
    </svg>
  );
};

// ---- S01 / S02: "Loose tabs sink ships" (the brief's S02 caption): a browser tab going down like a ship.
export const PosterTabs = () => (
  <AbsoluteFill style={{background: C.cream, overflow: 'hidden'}}>
    <div style={{position: 'absolute', left: 0, right: 0, top: 0, height: 1500, background: C.red}} />
    <Halftone color="rgba(0,0,0,0.12)" size={34} />
    <svg style={{position: 'absolute', left: 0, top: 900}} width={2550} height={2400}>
      <g transform="translate(1275 760) rotate(-24)">
        <path d="M -820 220 L -700 -300 Q -680 -380 -600 -380 H 600 Q 680 -380 700 -300 L 820 220 Z" fill={C.cream} stroke={C.ink} strokeWidth={34} />
        <text x={-560} y={-110} fontFamily={HEAD} fontWeight={700} fontSize={150} fill={C.ink}>New Tab</text>
        <g transform="translate(520 -160)" stroke={C.ink} strokeWidth={34} strokeLinecap="round">
          <line x1={-60} y1={-60} x2={60} y2={60} /><line x1={60} y1={-60} x2={-60} y2={60} /></g>
      </g>
      {[0, 1, 2, 3].map((k) => (
        <path key={k} d={`M -100 ${880 + k * 170} ${Array.from({length: 14}, (_, i) => `q 100 ${k % 2 ? -90 : -110} 200 0`).join(' ')} V 2400 H -100 Z`}
          fill={k % 2 ? '#2a261f' : C.ink} />))}
    </svg>
    <div style={{position: 'absolute', left: 0, right: 0, top: 170, textAlign: 'center', fontFamily: HEAD, fontWeight: 700,
      fontSize: 420, lineHeight: 0.92, color: C.cream, letterSpacing: '0.02em'}}>LOOSE<br />TABS</div>
    <div style={{position: 'absolute', left: 0, right: 0, top: 2560, textAlign: 'center', fontFamily: HEAD, fontWeight: 700,
      fontSize: 330, color: C.cream, letterSpacing: '0.03em'}}>SINK SHIPS</div>
    <Border color={C.ink} />
    <Footer dark>{ISSUER}</Footer>
  </AbsoluteFill>
);

// ---- S01: "Your memory is needed at the front" (Verse 1): a memory stick before red rays.
// The headline sits on a plain cream panel above the rays (user, Nov 27: ""YOUR MEMORY" is hard to read" when it was
// set straight over them), with a heavy rule where the rays begin, as the panel below it has.
export const PosterFront = () => (
  <AbsoluteFill style={{background: C.cream, overflow: 'hidden'}}>
    <Rays cx={1275} cy={1750} n={20} />
    <div style={{position: 'absolute', left: 0, right: 0, top: 0, height: 1110, background: C.cream,
      borderBottom: `26px solid ${C.ink}`}} />
    <Halftone color="rgba(0,0,0,0.10)" size={30} />
    <div style={{position: 'absolute', left: 0, right: 0, top: 190, textAlign: 'center', fontFamily: HEAD, fontWeight: 700,
      fontSize: 380, lineHeight: 0.95, color: C.ink}}>YOUR<br />MEMORY</div>
    <div style={{position: 'absolute', left: 375, top: 1480, transform: 'rotate(-12deg)'}}><Dimm /></div>
    <div style={{position: 'absolute', left: 140, right: 140, top: 2330, background: C.ink, color: C.cream, textAlign: 'center',
      fontFamily: HEAD, fontWeight: 700, fontSize: 205, lineHeight: 1.05, padding: '40px 0'}}>IS NEEDED<br />AT THE FRONT</div>
    <Border />
    <Footer />
  </AbsoluteFill>
);

// ---- S01: the title, "Ration your RAM" with S03's subtitle, on a perforated stamp.
export const PosterRation = () => (
  <AbsoluteFill style={{background: C.buff, overflow: 'hidden'}}>
    <Halftone color="rgba(0,0,0,0.12)" size={30} />
    <div style={{position: 'absolute', left: 380, top: 1060, width: 1790, height: 1320, background: C.cream,
      transform: 'rotate(-6deg)', outline: `26px dotted ${C.buff}`, outlineOffset: -10, boxShadow: '0 30px 0 rgba(0,0,0,0.25)'}}>
      <div style={{position: 'absolute', inset: 70, border: `16px solid ${C.red}`, display: 'flex', alignItems: 'center', justifyContent: 'center'}}>
        <div style={{transform: 'rotate(-8deg)', width: 1300}}><Dimm w={1300} h={320} chips={6} /></div>
      </div>
    </div>
    <div style={{position: 'absolute', left: 0, right: 0, top: 200, textAlign: 'center', fontFamily: HEAD, fontWeight: 700,
      fontSize: 360, lineHeight: 0.95, color: C.ink}}>RATION<br />YOUR RAM</div>
    <div style={{position: 'absolute', left: 0, right: 0, top: 2560, textAlign: 'center', fontFamily: TYPE, fontWeight: 700,
      fontSize: 110, color: C.ink}}>A Public Service Message</div>
    <Border />
    <Footer />
  </AbsoluteFill>
);

// ---- S11 / S14: the ration book. Printed on Letter landscape and folded in half: the outside sheet (back | front
// cover) and the inside sheet (rules | stamps). The stamps add up to the 970's memory: the fast part in plain
// stamps, the slow half-gig in one black stamp, as S16 draws it.
const g = facts.gtx970, STAMP_MB = 512;
const nFast = Math.round((g.fast_gb * 1024) / STAMP_MB), nSlow = Math.round((g.slow_gb * 1024) / STAMP_MB);
const Half = ({children, left, style}) => (
  <div style={{position: 'absolute', left: left ? 0 : 1650, top: 0, width: 1650, height: 2550, ...style}}>{children}</div>
);
const Fold = () => <div style={{position: 'absolute', left: 1648, top: 0, width: 4, height: 2550, background: 'rgba(0,0,0,0.18)'}} />;
export const BookOutside = () => (
  <AbsoluteFill style={{background: C.cream}}>
    <Half left style={{background: C.cream}}>
      <div style={{position: 'absolute', left: 170, right: 170, top: 1000, fontFamily: TYPE, fontSize: 62, lineHeight: 1.5, color: C.ink, textAlign: 'center'}}>
        Close all your tabs<br />like a good citizen can.</div>
      <div style={{position: 'absolute', left: 0, right: 0, bottom: 160, textAlign: 'center', fontFamily: TYPE, fontSize: 44, color: C.muted}}>{ISSUER}</div>
    </Half>
    <Half style={{background: C.buff}}>
      <Halftone color="rgba(0,0,0,0.10)" size={26} />
      <div style={{position: 'absolute', inset: 90, border: `14px solid ${C.ink}`}} />
      <div style={{position: 'absolute', left: 0, right: 0, top: 330, textAlign: 'center', fontFamily: HEAD, fontWeight: 700, fontSize: 250, lineHeight: 0.95, color: C.ink}}>
        MEMORY<br />RATION<br />BOOK</div>
      <div style={{position: 'absolute', left: 0, right: 0, top: 1170, textAlign: 'center', fontFamily: HEAD, fontWeight: 700, fontSize: 90,
        color: C.cream, background: C.red, padding: '16px 0', letterSpacing: '0.08em'}}>HOME BUILDERS' ISSUE</div>
      <div style={{position: 'absolute', left: 230, right: 230, top: 1520, fontFamily: TYPE, fontSize: 60, color: C.ink, lineHeight: 2.1}}>
        <div style={{borderBottom: `5px solid ${C.ink}`}}>Issued to</div>
        <div style={{borderBottom: `5px solid ${C.ink}`}}>Machine</div>
        <div style={{borderBottom: `5px solid ${C.ink}`}}>Memory on hand</div>
      </div>
      <div style={{position: 'absolute', left: 0, right: 0, bottom: 200, textAlign: 'center', fontFamily: TYPE, fontWeight: 700, fontSize: 48, color: C.ink}}>
        NOT TRANSFERABLE TO DATA CENTERS</div>
    </Half>
    <Fold />
  </AbsoluteFill>
);
const Stamp = ({slow}) => (
  <div style={{position: 'relative', width: 620, height: 470, background: slow ? C.ink : C.cream, outline: `14px dotted ${C.ink}`,
    outlineOffset: 18, color: slow ? C.cream : C.ink, textAlign: 'center'}}>
    <div style={{position: 'absolute', inset: 26, border: `8px solid ${slow ? C.cream : C.red}`}} />
    <div style={{fontFamily: HEAD, fontWeight: 700, fontSize: 190, lineHeight: 1, paddingTop: 70}}>{STAMP_MB}</div>
    <div style={{fontFamily: HEAD, fontWeight: 700, fontSize: 90, letterSpacing: '0.1em'}}>MB</div>
    <div style={{fontFamily: TYPE, fontWeight: 700, fontSize: 38, marginTop: 10}}>{slow ? 'SLOW AS TAR' : 'MEMORY STAMP'}</div>
  </div>
);
export const BookInside = () => (
  <AbsoluteFill style={{background: C.cream}}>
    <Half left>
      <div style={{position: 'absolute', left: 170, right: 170, top: 220, fontFamily: HEAD, fontWeight: 700, fontSize: 120, color: C.ink}}>RULES</div>
      <div style={{position: 'absolute', left: 170, right: 170, top: 420, fontFamily: TYPE, fontSize: 56, lineHeight: 1.55, color: C.ink}}>
        <p>1. Tear out one stamp for every tab you open.</p>
        <p>2. When the stamps are gone, the book is empty.</p>
        <p>3. The black stamp is the last half-gig. It runs slow as tar.</p>
        <p>4. Ration your RAM, darling.</p>
      </div>
    </Half>
    <Half>
      <div style={{position: 'absolute', left: 150, top: 110, display: 'grid', gridTemplateColumns: '620px 620px', columnGap: 110, rowGap: 92}}>
        {Array.from({length: nFast + nSlow}, (_, i) => <Stamp key={i} slow={i >= nFast} />)}
      </div>
    </Half>
    <Fold />
  </AbsoluteFill>
);

// ---- S38: the hoarder's drawer (user: "Let's go with 1+3. Make the books"). The new box's memory in books the size
// of the 970's: each book holds the 970's whole 4 GB in 512 MB stamps, none slow, and the drawer holds as many books
// as the new box's RAM and graphics card add up to (facts newbox_memory: 64 + 32 GB = 24 books). One composition
// frame per book: frame n is book n + 1, numbered "n OF 24", the RAM's books first.
const nb = facts.newbox_memory;
const hoardStamps = Math.round((nb.book_gb * 1024) / STAMP_MB);
const ramBooks = nb.ram_gb / nb.book_gb;
const Typed = ({children}) => (
  <span style={{position: 'absolute', right: 0, bottom: 6, fontFamily: TYPE, fontWeight: 700, fontSize: 64, color: C.red}}>{children}</span>
);
export const HoardBookOutside = () => {
  const n = useCurrentFrame() + 1;
  const kind = n <= ramBooks ? 'SYSTEM MEMORY' : 'GRAPHICS CARD';
  return (
    <AbsoluteFill style={{background: C.cream}}>
      <Half left style={{background: C.cream}}>
        <div style={{position: 'absolute', left: 170, right: 170, top: 1000, fontFamily: TYPE, fontSize: 62, lineHeight: 1.5, color: C.ink, textAlign: 'center'}}>
          I've got plenty, but I'm doing<br />the best that I can.</div>
        <div style={{position: 'absolute', left: 0, right: 0, bottom: 160, textAlign: 'center', fontFamily: TYPE, fontSize: 44, color: C.muted}}>{ISSUER}</div>
      </Half>
      <Half style={{background: C.buff}}>
        <Halftone color="rgba(0,0,0,0.10)" size={26} />
        <div style={{position: 'absolute', inset: 90, border: `14px solid ${C.ink}`}} />
        <div style={{position: 'absolute', left: 0, right: 0, top: 330, textAlign: 'center', fontFamily: HEAD, fontWeight: 700, fontSize: 250, lineHeight: 0.95, color: C.ink}}>
          MEMORY<br />RATION<br />BOOK</div>
        <div style={{position: 'absolute', left: 0, right: 0, top: 1170, textAlign: 'center', fontFamily: HEAD, fontWeight: 700, fontSize: 90,
          color: C.cream, background: C.red, padding: '16px 0', letterSpacing: '0.08em'}}>HOME BUILDERS' ISSUE</div>
        <div style={{position: 'absolute', left: 230, right: 230, top: 1520, fontFamily: TYPE, fontSize: 60, color: C.ink, lineHeight: 2.1}}>
          <div style={{position: 'relative', borderBottom: `5px solid ${C.ink}`}}>Issued to</div>
          <div style={{position: 'relative', borderBottom: `5px solid ${C.ink}`}}>Machine<Typed>THE NEW BOX</Typed></div>
          <div style={{position: 'relative', borderBottom: `5px solid ${C.ink}`}}>Memory on hand<Typed>{nb.book_gb} GB</Typed></div>
          <div style={{position: 'relative', borderBottom: `5px solid ${C.ink}`}}>From<Typed>{kind}</Typed></div>
        </div>
        <div style={{position: 'absolute', right: 250, top: 2070, transform: 'rotate(-6deg)', border: `12px solid ${C.red}`, color: C.red,
          padding: '14px 34px', fontFamily: HEAD, fontWeight: 700, fontSize: 92, letterSpacing: '0.06em', background: 'rgba(240,233,216,0.6)'}}>
          BOOK {n} OF {nb.books}</div>
        <div style={{position: 'absolute', left: 0, right: 0, bottom: 200, textAlign: 'center', fontFamily: TYPE, fontWeight: 700, fontSize: 48, color: C.ink}}>
          NOT TRANSFERABLE TO DATA CENTERS</div>
      </Half>
      <Fold />
    </AbsoluteFill>
  );
};
export const HoardBookInside = () => (
  <AbsoluteFill style={{background: C.cream}}>
    <Half left>
      <div style={{position: 'absolute', left: 170, right: 170, top: 220, fontFamily: HEAD, fontWeight: 700, fontSize: 120, color: C.ink}}>RULES</div>
      <div style={{position: 'absolute', left: 170, right: 170, top: 420, fontFamily: TYPE, fontSize: 56, lineHeight: 1.55, color: C.ink}}>
        <p>1. Tear out one stamp for every tab you open.</p>
        <p>2. When the stamps are gone, open the next book.</p>
        <p>3. Keep the other books hush-hush.</p>
        <p>4. Ration your RAM, darling.</p>
      </div>
    </Half>
    <Half>
      <div style={{position: 'absolute', left: 150, top: 110, display: 'grid', gridTemplateColumns: '620px 620px', columnGap: 110, rowGap: 92}}>
        {Array.from({length: hoardStamps}, (_, i) => <Stamp key={i} />)}
      </div>
    </Half>
    <Fold />
  </AbsoluteFill>
);

// ---- S18: the scrap-drive bin's label ("For the data centers").
export const ScrapLabel = () => (
  <AbsoluteFill style={{background: C.cream, overflow: 'hidden'}}>
    <div style={{position: 'absolute', left: -200, top: 0, width: 1200, height: 2550, background: C.red, transform: 'skewX(-14deg)'}} />
    <Halftone color="rgba(0,0,0,0.10)" size={30} />
    <div style={{position: 'absolute', left: 120, top: 260, fontFamily: HEAD, fontWeight: 700, fontSize: 300, lineHeight: 0.9, color: C.cream}}>SCRAP<br />DRIVE</div>
    <div style={{position: 'absolute', left: 1080, right: 140, top: 820, fontFamily: HEAD, fontWeight: 700, fontSize: 330, lineHeight: 0.92, color: C.ink}}>
      FOR THE<br />DATA<br />CENTERS</div>
    <div style={{position: 'absolute', left: 1090, top: 2080, fontFamily: TYPE, fontWeight: 700, fontSize: 70, color: C.ink}}>MEMORY ACCEPTED HERE</div>
    <Border inset={60} />
  </AbsoluteFill>
);

// ---- Textures for the rendered shots (user, Nov 26: "Let's do some of these are as renders and/or Remotion"): S02's check
// (user: "make a mockup of the check, I can't find mine"), S15's box (user: "I don't have the box anymore, this will have
// to be mocked up") and S18's memory-stick label. Blender maps them onto the models (scenes/blender/lib/ryr_kit.py).
// Mockups, never copies: no maker's name, logo or trade dress on the box; on the check, the settlement's amount
// (config/claims.json gtx970_settlement) and nothing that would make it a real record: no date, check number, bank,
// routing or account numbers, or real signature.
const settle = facts.claims.gtx970_settlement;
const Guilloche = ({w, h, color, n = 26}) => (
  <svg style={{position: 'absolute', inset: 0}} width={w} height={h}>
    {Array.from({length: n}, (_, k) => {
      const pts = Array.from({length: 241}, (_, i) => {
        const x = (i / 240) * w;
        const y = h * (0.08 + 0.84 * k / (n - 1)) + 26 * Math.sin(x / 61 + k * 0.7) + 14 * Math.sin(x / 23 - k * 1.3);
        return `${i ? 'L' : 'M'} ${x.toFixed(1)} ${y.toFixed(1)}`;
      }).join(' ');
      return <path key={k} d={pts} stroke={color} strokeWidth={3} fill="none" />;
    })}
  </svg>
);
export const SettlementCheck = () => (
  <AbsoluteFill style={{background: C.paper, color: C.ink, overflow: 'hidden'}}>
    <Guilloche w={2550} h={1050} color="rgba(216,195,154,0.55)" />
    <div style={{position: 'absolute', inset: 34, border: `6px solid ${C.ink}`}} />
    <div style={{position: 'absolute', inset: 50, border: `2px solid ${C.ink}`}} />
    <div style={{position: 'absolute', left: 110, top: 90, fontFamily: HEAD, fontWeight: 700, fontSize: 92, letterSpacing: '0.03em'}}>{settle.payer}</div>
    <div style={{position: 'absolute', left: 114, top: 205, fontFamily: TYPE, fontWeight: 700, fontSize: 34, letterSpacing: '0.08em'}}>CLASS ACTION SETTLEMENT PAYMENT</div>
    <div style={{position: 'absolute', right: 120, top: 120, fontFamily: TYPE, fontSize: 36, display: 'flex', alignItems: 'flex-end', gap: 16}}>
      DATE<div style={{width: 420, borderBottom: `4px solid ${C.ink}`, height: 40}} /></div>
    <div style={{position: 'absolute', left: 110, top: 400, fontFamily: TYPE, fontWeight: 700, fontSize: 32, lineHeight: 1.1}}>PAY TO THE<br />ORDER OF</div>
    <div style={{position: 'absolute', left: 380, top: 380, width: 1500, borderBottom: `4px solid ${C.ink}`, fontFamily: TYPE, fontWeight: 700, fontSize: 66,
      paddingLeft: 30}}>{settle.payee}</div>
    <div style={{position: 'absolute', right: 120, top: 360, width: 420, height: 120, border: `6px solid ${C.ink}`, background: C.paper, display: 'flex',
      alignItems: 'center', justifyContent: 'center', fontFamily: TYPE, fontWeight: 700, fontSize: 84}}>{money(settle.per_card_usd)}</div>
    <div style={{position: 'absolute', left: 110, right: 120, top: 560, borderBottom: `4px solid ${C.ink}`, fontFamily: TYPE, fontWeight: 700, fontSize: 56,
      display: 'flex', justifyContent: 'space-between', paddingLeft: 30}}>
      <span>{settle.amount_words.replace(/ DOLLARS$/, '')} ———————</span><span style={{fontSize: 36, alignSelf: 'flex-end'}}>DOLLARS</span></div>
    <div style={{position: 'absolute', left: 110, top: 800, fontFamily: TYPE, fontSize: 36, display: 'flex', alignItems: 'flex-end', gap: 16}}>
      MEMO<div style={{width: 760, borderBottom: `4px solid ${C.ink}`, fontFamily: TYPE, fontWeight: 700, fontSize: 46, paddingLeft: 20}}>ONE GTX 970</div></div>
    <svg style={{position: 'absolute', right: 160, top: 700}} width={760} height={140}>
      <path d="M 20 100 C 60 20, 90 20, 100 80 S 150 130, 180 60 S 240 10, 260 90 C 280 130, 330 40, 370 70 S 450 110, 480 50 C 500 20, 540 120, 600 70 S 700 60, 740 90"
        stroke={C.ink} strokeWidth={6} fill="none" strokeLinecap="round" />
    </svg>
    <div style={{position: 'absolute', right: 120, top: 850, width: 820, borderTop: `4px solid ${C.ink}`, fontFamily: TYPE, fontSize: 30,
      textAlign: 'center', paddingTop: 8}}>AUTHORIZED SIGNATURE</div>
  </AbsoluteFill>
);

// S15's box: 290 x 210 x 60 mm at 300 dpi. A card box in the newsreel's own lettering, the model's name and its
// memory as facts.json has it (docs/setup.md), and a sticker: the "4GB" label the lyric is about.
const BOX = {w: 3425, h: 2480, d: 709};
const Facets = ({w, h}) => (
  <svg style={{position: 'absolute', inset: 0}} width={w} height={h}>
    <path d={`M 0 ${h * 0.62} L ${w * 0.55} 0 L ${w * 0.72} 0 L 0 ${h * 0.86} Z`} fill="#2b2a28" />
    <path d={`M ${w * 0.3} ${h} L ${w} ${h * 0.18} L ${w} ${h * 0.3} L ${w * 0.42} ${h} Z`} fill="#242321" />
    <path d={`M 0 ${h * 0.9} L ${w * 0.78} 0 L ${w * 0.8} 0 L 0 ${h * 0.93} Z`} fill={C.red} />
  </svg>
);
const CardDrawing = () => (
  <svg style={{position: 'absolute', left: 1700, top: 300}} width={1550} height={1100} viewBox="0 0 1550 1100">
    <g transform="rotate(-8 775 550)">
      <rect x={60} y={260} width={1400} height={560} rx={40} fill="#3a3936" stroke={C.cream} strokeWidth={10} />
      {[420, 1060].map((cx) => (
        <g key={cx}>
          <circle cx={cx} cy={540} r={230} fill="#161614" stroke={C.cream} strokeWidth={8} />
          {Array.from({length: 9}, (_, i) => (
            <path key={i} transform={`rotate(${i * 40} ${cx} 540)`} d={`M ${cx} 540 Q ${cx + 90} 430 ${cx + 30} 330 L ${cx - 10} 340 Q ${cx + 40} 440 ${cx} 540 Z`} fill="#55534e" />))}
          <circle cx={cx} cy={540} r={60} fill="#2b2a28" stroke={C.cream} strokeWidth={6} />
        </g>))}
      <rect x={60} y={820} width={900} height={40} fill={C.buff} />
    </g>
  </svg>
);
export const GpuBoxFront = () => (
  <AbsoluteFill style={{background: '#121211', overflow: 'hidden', color: C.cream}}>
    <Facets w={BOX.w} h={BOX.h} />
    <CardDrawing />
    <div style={{position: 'absolute', left: 200, top: 210, fontFamily: HEAD, fontWeight: 500, fontSize: 110, letterSpacing: '0.3em'}}>GRAPHICS CARD</div>
    <div style={{position: 'absolute', left: 180, top: 360, fontFamily: HEAD, fontWeight: 700, fontSize: 640, lineHeight: 0.9}}>GTX<br />970</div>
    <div style={{position: 'absolute', left: 1500, top: 1620, width: 640, height: 640, borderRadius: '50%', background: C.cream, color: C.ink,
      transform: 'rotate(-10deg)', display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center',
      boxShadow: `0 0 0 14px ${C.ink}, 0 0 0 26px ${C.cream}`}}>
      <div style={{fontFamily: HEAD, fontWeight: 700, fontSize: 300, lineHeight: 0.9}}>{g.total_gb}GB</div>
      <div style={{fontFamily: HEAD, fontWeight: 700, fontSize: 84, letterSpacing: '0.2em'}}>MEMORY</div>
    </div>
  </AbsoluteFill>
);
export const GpuBoxSide = () => (
  <AbsoluteFill style={{background: '#121211', color: C.cream, display: 'flex', alignItems: 'center', justifyContent: 'space-between', padding: '0 180px'}}>
    <div style={{fontFamily: HEAD, fontWeight: 700, fontSize: 380}}>GTX 970</div>
    <div style={{fontFamily: HEAD, fontWeight: 700, fontSize: 260, background: C.cream, color: C.ink, padding: '0 50px'}}>{g.total_gb}GB</div>
  </AbsoluteFill>
);
export const GpuBoxEnd = () => (
  <AbsoluteFill style={{background: '#121211', color: C.cream, alignItems: 'center', justifyContent: 'center'}}>
    <div style={{fontFamily: HEAD, fontWeight: 700, fontSize: 360}}>GTX 970</div>
  </AbsoluteFill>
);

// S18's memory sticks: the white label on the chips, the generation only (as the printable models had it), no
// brand or capacity. The bars are a fixed pattern, not a code.
export const DimmLabel = ({gen = 'DDR4'}) => (
  <AbsoluteFill style={{background: '#f4f2ec', color: C.ink, padding: '30px 50px', display: 'flex', flexDirection: 'row', alignItems: 'center', gap: 50}}>
    <div style={{fontFamily: HEAD, fontWeight: 700, fontSize: 210, lineHeight: 1}}>{gen}</div>
    <svg width={420} height={220}>
      {Array.from({length: 46}, (_, i) => {
        const w = [3, 6, 3, 9, 3, 3, 6][(i * 5) % 7];
        return <rect key={i} x={i * 9} y={10} width={w} height={150} fill={C.ink} />;
      })}
      <rect x={0} y={180} width={410} height={22} fill={C.muted} />
    </svg>
  </AbsoluteFill>
);

// ---- S17: the old box's power-on screen, typed from the old box's own readings (scripts/kepler_facts.py; user, Nov 27:
// "Check kepler directly for something compelling"), since it couldn't be captured. Its firmware has been dated
// 06/17/2016 ever since; the CPU is the one the song calls twelve winters old. The maker's and the CPU maker's names
// are left off (the brief keeps them to the end card). A depiction for the render, not a capture.
export const PostScreen = () => {
  const k = kepler.fields;
  const line = {fontFamily: TYPE, fontWeight: 700, fontSize: 58, lineHeight: 1.45, color: '#c9c9c9', whiteSpace: 'pre'};
  return (
    <AbsoluteFill style={{background: '#050505', padding: '110px 120px'}}>
      <div style={line}>{`Version ${k.bios_version}`}</div>
      <div style={{...line, color: '#ececec'}}>{`BIOS Date : ${k.bios_date}`}</div>
      <div style={line}>{' '}</div>
      <div style={line}>{`CPU Type  : ${k.cpu}`}</div>
      <div style={line}>{`CPU Speed : ${k.cpu_max_ghz} GHz max`}</div>
      <div style={line}>{`Cores     : ${k.cores}   Threads : ${k.threads}`}</div>
      <div style={line}>{' '}</div>
      <div style={line}>{' '}</div>
      <div style={{...line, color: '#9a9a9a'}}>{'Press DEL to run Setup'}</div>
    </AbsoluteFill>
  );
};

export const PROPS = [
  {id: 'PropPosterTabs', component: PosterTabs, ...LETTER, file: 'poster_loose-tabs-sink-ships', shots: 'S01, S02 (S16 insert)'},
  {id: 'PropPosterFront', component: PosterFront, ...LETTER, file: 'poster_your-memory-is-needed', shots: 'S01'},
  {id: 'PropPosterRation', component: PosterRation, ...LETTER, file: 'poster_ration-your-ram', shots: 'S01'},
  {id: 'PropBookOutside', component: BookOutside, ...LETTER_LAND, file: 'ration-book_1-outside', shots: 'S11, S14'},
  {id: 'PropBookInside', component: BookInside, ...LETTER_LAND, file: 'ration-book_2-inside', shots: 'S11, S14'},
  {id: 'PropScrapLabel', component: ScrapLabel, ...LETTER_LAND, file: 'scrap-bin-label', shots: 'S18'},
  {id: 'PropHoardOutside', component: HoardBookOutside, ...LETTER_LAND, file: 'hoard-book_1-outside', shots: 'S38', frames: nb.books},
  {id: 'PropHoardInside', component: HoardBookInside, ...LETTER_LAND, file: 'hoard-book_2-inside', shots: 'S38'},
  // textures for the renders (scripts/render_textures.sh -> assets/render/textures/), not for printing
  {id: 'TexPostScreen', component: PostScreen, width: 1600, height: 1200, file: 'post-screen', shots: 'S17', texture: true},
  {id: 'TexCheck', component: SettlementCheck, width: 2550, height: 1050, file: 'check', shots: 'S02', texture: true},
  {id: 'TexBoxFront', component: GpuBoxFront, width: BOX.w, height: BOX.h, file: 'gpu-box_front', shots: 'S15', texture: true},
  {id: 'TexBoxSide', component: GpuBoxSide, width: BOX.w, height: BOX.d, file: 'gpu-box_side', shots: 'S15', texture: true},
  {id: 'TexBoxEnd', component: GpuBoxEnd, width: BOX.h, height: BOX.d, file: 'gpu-box_end', shots: 'S15', texture: true},
  {id: 'TexDimmLabel', component: DimmLabel, width: 1100, height: 330, file: 'dimm-label_ddr4', shots: 'S18', texture: true},
  {id: 'TexDimmLabelDdr3', component: DimmLabel, props: {gen: 'DDR3'}, width: 1100, height: 330, file: 'dimm-label_ddr3', shots: 'S18 (scrap)', texture: true},
  {id: 'TexDimmLabelDdr5', component: DimmLabel, props: {gen: 'DDR5'}, width: 1100, height: 330, file: 'dimm-label_ddr5', shots: 'S18 (scrap)', texture: true},
];
