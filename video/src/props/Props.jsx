import {AbsoluteFill, useCurrentFrame} from 'remotion';
import {C, HEAD, Halftone, TYPE} from '../theme.js';
import facts from '../data/facts.json';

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

// A memory stick (DIMM), drawn flat: board, chips, the key notch and the gold contacts.
const Dimm = ({w = 1800, h = 420, chips = 8}) => (
  <svg width={w} height={h} viewBox={`0 0 ${w} ${h}`}>
    <path d={`M 0 0 H ${w} V ${h - 70} H ${w * 0.58 + 40} V ${h - 20} H ${w * 0.58} V ${h - 70} H 0 Z`} fill={C.ink} />
    {Array.from({length: chips}, (_, i) => (
      <rect key={i} x={70 + i * ((w - 140) / chips)} y={70} width={(w - 140) / chips - 34} height={h - 200} fill="#3b362d" stroke={C.cream} strokeWidth={6} />))}
    {Array.from({length: 60}, (_, i) => (
      <rect key={i} x={30 + i * ((w - 60) / 60)} y={h - 66} width={(w - 60) / 60 - 10} height={58} fill={C.buff} />))}
  </svg>
);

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
export const PosterFront = () => (
  <AbsoluteFill style={{background: C.cream, overflow: 'hidden'}}>
    <Rays cx={1275} cy={1750} n={20} />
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

export const PROPS = [
  {id: 'PropPosterTabs', component: PosterTabs, ...LETTER, file: 'poster_loose-tabs-sink-ships', shots: 'S01, S02 (S16 insert)'},
  {id: 'PropPosterFront', component: PosterFront, ...LETTER, file: 'poster_your-memory-is-needed', shots: 'S01'},
  {id: 'PropPosterRation', component: PosterRation, ...LETTER, file: 'poster_ration-your-ram', shots: 'S01'},
  {id: 'PropBookOutside', component: BookOutside, ...LETTER_LAND, file: 'ration-book_1-outside', shots: 'S11, S14'},
  {id: 'PropBookInside', component: BookInside, ...LETTER_LAND, file: 'ration-book_2-inside', shots: 'S11, S14'},
  {id: 'PropScrapLabel', component: ScrapLabel, ...LETTER_LAND, file: 'scrap-bin-label', shots: 'S18'},
  {id: 'PropHoardOutside', component: HoardBookOutside, ...LETTER_LAND, file: 'hoard-book_1-outside', shots: 'S38', frames: nb.books},
  {id: 'PropHoardInside', component: HoardBookInside, ...LETTER_LAND, file: 'hoard-book_2-inside', shots: 'S38'},
];
