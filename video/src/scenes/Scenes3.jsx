import {AbsoluteFill, Audio, Img, Sequence, interpolate, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {ShotDuration, useShotDuration} from '../shot.js';
import {C, HEAD, Halftone, Stage, TYPE, W} from '../theme.js';
import {CabinetMonitor, castAt} from '../Monitor.jsx';
import {useShow} from '../Bare.jsx';
import facts from '../data/facts.json';
import timeline from '../data/timeline.json';
import castS10 from '../data/cast_s10.json';
import castTake from '../data/cast_take.json';
import review from '../data/review_act2a.json';
import reviewSong from '../data/review_song.json';
import {Thermometer, TimeCard} from './Scenes2.jsx';

// S shots built from real recordings and captures (S10, S27a; S24, cut Nov 27, below unused), the end card, and the
// S10 -> S11 newspaper.
// Every number comes from facts.json, a recording's own timestamps, or the capture's data; nothing is typed in here.

const ease = (f, a, b) => interpolate(f, [a, b], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
const smooth = (x) => x * x * (3 - 2 * x);
const clock = (s) => `${Math.floor(s / 60)}:${String(Math.floor(s % 60)).padStart(2, '0')}`;
const CABINETS = timeline.cabinets;   // by box, the user's picks: the new box's 1101, the old box's 1103 (worn)
const Label = ({children, dark = true}) => (useShow('labels')
  ? <div style={{position: 'absolute', left: 30, top: 52, fontFamily: TYPE, fontSize: 20, color: dark ? C.cream : C.ink}}>{children}</div>
  : null);

// The longest stretch a recording printed nothing, from its own timestamps.
const longestSilence = (rec) => {
  let best = {from: 0, to: 0};
  for (let i = 0; i + 1 < rec.events.length; i++) {
    const a = rec.events[i].t, b = rec.events[i + 1].t;
    if (b - a > best.to - best.from) best = {from: a, to: b};
  }
  return best;
};

// ---- S10: the 970's real terminal during its one finished run (runs/old/intro/20261105-105703). It has no progress
// bar: through the diffusion it printed nothing at all, so the recording plays up to that line and holds while the
// silence it recorded counts up beside it. The thermometer (Scenes2) runs from the same run's nvidia-smi log.
export const TerminalThermo = () => {
  const f = useCurrentFrame();
  const d = useShotDuration();
  const gap = longestSilence(castS10);
  const play = ease(f, 0, d * 0.3);
  const t = play * gap.from + 0.001;
  const quiet = ease(f, d * 0.3, d * 0.92) * (gap.to - gap.from);
  return (
    <AbsoluteFill style={{background: C.paper, filter: 'grayscale(1)'}}>
      <Halftone />
      <Stage>
      <div style={{position: 'absolute', left: 36, top: 96}}>
        <CabinetMonitor asset={CABINETS.old_box} text={castAt(castS10, t, 34)} height={640} cols={72} worn />
        <div style={{width: 590, marginTop: 12, fontFamily: TYPE, fontSize: 30, color: C.ink, background: C.cream,
          border: `4px solid ${C.ink}`, padding: '6px 14px', opacity: ease(f, d * 0.3, d * 0.34), fontVariantNumeric: 'tabular-nums'}}>
          no new output for {clock(quiet)}</div>
      </div>
      <div style={{position: 'absolute', left: 700, top: 170, width: 1440, height: 1080, transform: 'scale(0.6)', transformOrigin: '0 0'}}>
        <Thermometer />
      </div>
      </Stage>
      <Label dark={false}>S10 · real terminal · {castS10.source.split('/').slice(0, 4).join('/')}</Label>
    </AbsoluteFill>
  );
};

// ---- S24 (superseded Nov 27, unused; kept): the new box's batch (the render that made take 4, the run S05 shows)
// finishing almost at once: its real terminal fast-forwarded to its last line, then the side-by-side time card. The
// card set the old box's ACE-Step intro against the new box's YuE2 song, two models, after the ACE-Step bring-up was
// cut; S24 is now the terminal alone, pushed in (Animatic.jsx TERMINAL_SHOTS).
export const BatchThenTime = () => {
  const f = useCurrentFrame();
  const d = useShotDuration();
  const cut = Math.round(d * 0.4);
  const t = ease(f, 0, cut - 5) * castTake.duration_s + 0.001;
  return (
    <AbsoluteFill>
      <Sequence durationInFrames={cut} name="batch terminal">
        <AbsoluteFill style={{background: '#1b1812', alignItems: 'center', justifyContent: 'center', filter: 'grayscale(1) contrast(1.08)'}}>
          <CabinetMonitor asset={CABINETS.new_box} text={castAt(castTake, t, 22)} height={930} cols={66} />
          <Label>S24 · real terminal · {castTake.source.split('/').slice(1, 4).join('/')}</Label>
        </AbsoluteFill>
      </Sequence>
      <Sequence from={cut} durationInFrames={d - cut} name="time card">
        <ShotDuration.Provider value={d - cut}><TimeCard /></ShotDuration.Provider></Sequence>
    </AbsoluteFill>
  );
};

// ---- S27d: the real review page again (user, Nov 27: "S27d: script something using the actual review page
// (read-only)"): the song's section as captured (scripts/review_capture.mjs, scripts/build_review_song.py), on the new box's
// clean screen. It opens on the score the takes came from, version A's edit of score 1 with its APPROVED stamp, then
// scrolls down the real page to the take stage it rendered, ending on take 4, CHOSEN. Nothing on it is re-typeset.
export const ReviewApprove = () => {
  const f = useCurrentFrame();
  const d = useShotDuration();
  const H = 930, k = H / 985;
  // The right part of the page (from x 600), where both stamps are, so they can be read on the small screen.
  const X0 = 560, sw = 572 * k, sh = 483 * k, scale = sw / (reviewSong.width + 60 - X0);   // 60 px clear of the corners
  const viewH = sh / scale;                                          // page pixels on the screen at once
  const y0 = reviewSong.approved.y - 70;                             // the approved card's top, its stamp
  const y1 = reviewSong.chosen.y + reviewSong.chosen.h + 60 - viewH; // down to the chosen take's foot
  const y = (y0 + (y1 - y0) * smooth(ease(f, 9, d - 9))) * scale;
  return (
    <AbsoluteFill style={{background: '#1b1812', alignItems: 'center', justifyContent: 'center', filter: 'grayscale(1) contrast(1.05)'}}>
      <CabinetMonitor asset={CABINETS.new_box} height={H}>
        <Img src={staticFile('gen/review_song.png')} style={{position: 'absolute', left: -X0 * scale, top: -y,
          width: reviewSong.width * scale, height: reviewSong.height * scale, maxWidth: 'none'}} />
      </CabinetMonitor>
      <Label>S27d · the real review page · the approved score, then the take chosen from its render</Label>
    </AbsoluteFill>
  );
};

// ---- S27a: the real review page (scripts/review_capture.mjs, read-only) scrolling through Act 2a's takes and the
// user's notes, on the cabinet monitor. Under the line, a snatch of whichever take is centred on the screen at that
// moment, from the middle of the take (a rule, so nothing is picked by hand or by Claude).
const COL_X = 300;                       // the page's new-box column starts here (the old-box column is empty)
const SNATCHES = 6, SNATCH_FRAMES = 11, SNATCH_VOL = 0.3;
const scrollOf = (f, d) => smooth(ease(f, 2, d - 4));
export const ReviewScroll = () => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const d = useShotDuration();
  const H = 930, k = H / 985;                                     // the monitor's height and its still's scale
  // The screen is the still's screen box at this height (monitor_cutouts.json); the page fills its width.
  const sw = 572 * k, sh = 483 * k, scale = sw / (review.width - COL_X);
  const travel = review.height * scale - sh;
  const yAt = (fr) => scrollOf(fr, d) * travel;
  const centreTake = (fr) => {
    const y = (yAt(fr) + sh / 2) / scale;
    return review.takes.reduce((a, t) => {
      const dt = Math.abs(t.y + t.h / 2 - y), da = Math.abs(a.y + a.h / 2 - y);
      return dt < da - 1 || (Math.abs(dt - da) <= 1 && t.x < a.x) ? t : a;
    });
  };
  const step = Math.floor(d / SNATCHES);
  return (
    <AbsoluteFill style={{background: '#1b1812', alignItems: 'center', justifyContent: 'center', filter: 'grayscale(1) contrast(1.05)'}}>
      <CabinetMonitor asset={CABINETS.new_box} height={H}>
        <Img src={staticFile('gen/review_act2a.png')} style={{position: 'absolute', left: -COL_X * scale, top: -yAt(f),
          width: review.width * scale, height: review.height * scale, maxWidth: 'none'}} />
      </CabinetMonitor>
      <Label>S27a · the real review page · {review.count} ACE-Step takes, {facts.act2a_keys.chosen || 'none'} chosen</Label>
      {Array.from({length: SNATCHES}, (_, i) => {
        const at = i * step, take = centreTake(at + SNATCH_FRAMES / 2);
        return (
          <Sequence key={i} from={at} durationInFrames={SNATCH_FRAMES} name={`snatch ${take.id}`}>
            <Audio src={staticFile(take.src)} trimBefore={Math.round((take.duration_s / 2) * fps)}
              volume={(fr) => interpolate(fr, [0, 3, SNATCH_FRAMES - 3, SNATCH_FRAMES], [0, SNATCH_VOL, SNATCH_VOL, 0])} />
          </Sequence>);
      })}
    </AbsoluteFill>
  );
};

// ---- S10 -> S11: the spinning newspaper. An invented paper (no real masthead) and a lyric for the subhead; the body
// is greeked rules, so no news is made up and no number appears.
export const Newspaper = ({spin = 14}) => {
  const f = useCurrentFrame();
  const p = smooth(ease(f, 0, spin));
  return (
    <AbsoluteFill style={{alignItems: 'center', justifyContent: 'center', background: `rgba(10,9,7,${0.85 * p})`, filter: 'grayscale(1)'}}>
      <div style={{width: 1000, height: 760, background: '#ece6d6', padding: '34px 44px', boxShadow: '0 30px 60px rgba(0,0,0,0.6)',
        transform: `rotate(${(1 - p) * 900 - 4}deg) scale(${0.04 + 0.96 * p})`, color: C.ink}}>
        <div style={{display: 'flex', justifyContent: 'space-between', fontFamily: TYPE, fontSize: 20, borderBottom: `2px solid ${C.ink}`}}>
          <span>HOME EDITION</span><span style={{fontFamily: HEAD, fontWeight: 700, letterSpacing: '0.2em'}}>EXTRA</span><span>FINAL</span></div>
        <div style={{fontFamily: HEAD, fontWeight: 700, fontSize: 70, textAlign: 'center', letterSpacing: '0.06em', margin: '8px 0',
          borderBottom: `6px double ${C.ink}`}}>THE DAILY ALLOCATION</div>
        <div style={{fontFamily: HEAD, fontWeight: 700, fontSize: 132, lineHeight: 0.95, textAlign: 'center', marginTop: 10}}>RATIONING<br />BEGINS</div>
        {/* the real quote, verbatim, with its source in facts (config/claims.json altman_dram; user: "Oh put the Sam
            Altman quote on the newspaper", production log 105) */}
        <div style={{fontFamily: TYPE, fontWeight: 700, fontSize: 25, lineHeight: 1.3, textAlign: 'center', margin: '16px 20px 4px'}}>
          “{facts.claims.altman_dram.quote}”</div>
        <div style={{fontFamily: TYPE, fontSize: 18, textAlign: 'center', letterSpacing: '0.06em', marginBottom: 16}}>
          — {facts.claims.altman_dram.attribution}</div>
        <div style={{display: 'flex', gap: 26}}>
          <div style={{width: 300, height: 130, background: '#6d675c', position: 'relative'}}><Halftone color="rgba(0,0,0,0.35)" size={6} /></div>
          {[0, 1].map((c) => (
            <div key={c} style={{flex: 1}}>
              {Array.from({length: 7}, (_, i) => (
                <div key={i} style={{height: 7, margin: '0 0 11px', background: '#8d877a', width: `${i % 4 === 3 ? 62 : 100}%`}} />))}
            </div>))}
        </div>
      </div>
    </AbsoluteFill>
  );
};

// ---- END: the end card (config/credits.json, filled and timed by scripts/build_facts.py; production log 143). In
// order: what it took (every logged run's time and energy, a full total at the bottom), what's generated, rendered,
// drawn and real, the sources in plain words, the credits with the repository, and the series title. Each card holds
// for its reading time (the siblings' pace rule), so the END shot is as long as the cards take. The logs' entry titles
// left the video on Nov 27 (user: "let's drop the logs from the video"), and with them the shot IDs on the sources.
const hm = (s) => `${Math.floor(s / 3600)}:${String(Math.round((s % 3600) / 60)).padStart(2, '0')}`;
const kwh = (w) => `${(w / 1000).toFixed(2)} kWh`;
export const EndCard = () => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const e = facts.endcard, cards = e.cards.cards, pw = e.power;
  const c = cards.find((x) => f >= Math.round(x.at_s * fps) && f < Math.round((x.at_s + x.s) * fps)) || cards[cards.length - 1];
  const local = f - Math.round(c.at_s * fps);
  const inAt = (i, step = 4) => ease(local, 6 + i * step, 14 + i * step);   // lines settle in one after another
  const H1 = ({children, size = 60}) => <div style={{fontFamily: HEAD, fontWeight: 700, fontSize: size, letterSpacing: '0.04em', marginBottom: 22, whiteSpace: 'nowrap'}}>{children}</div>;
  return (
    <AbsoluteFill style={{background: C.ink, color: C.cream, padding: '64px 100px', filter: 'grayscale(1)'}}>
      {c.part === 'power' && (<>
        <H1>{c.title}</H1>
        <div style={{display: 'flex', fontFamily: TYPE, fontSize: 20, color: C.buff, paddingBottom: 8, borderBottom: `3px solid ${C.cream}`}}>
          <div style={{width: 830}}>{c.columns[0]}</div><div style={{width: 90, textAlign: 'right'}}>{c.columns[1]}</div>
          <div style={{width: 120, textAlign: 'right'}}>{c.columns[2]}</div><div style={{width: 200, textAlign: 'right'}}>{c.columns[3]}</div></div>
        {c.rows.map((r, i) => { const v = pw.rows[r.key]; return (
          <div key={r.key} style={{display: 'flex', fontFamily: TYPE, fontSize: 24, padding: '9px 0', borderBottom: `2px dashed ${C.muted}`, opacity: inAt(i, 3)}}>
            <div style={{width: 830}}>{r.what}</div><div style={{width: 90, textAlign: 'right'}}>{v.runs}</div>
            <div style={{width: 120, textAlign: 'right'}}>{hm(v.wall_s)}</div><div style={{width: 200, textAlign: 'right'}}>{kwh(v.wh)}</div></div>); })}
        <div style={{display: 'flex', fontFamily: TYPE, fontWeight: 700, fontSize: 26, padding: '12px 0', borderBottom: `4px double ${C.cream}`,
          opacity: inAt(c.rows.length, 3)}}>
          <div style={{width: 830}}>{c.total_label}</div><div style={{width: 90, textAlign: 'right'}}>{pw.total.runs}</div>
          <div style={{width: 120, textAlign: 'right'}}>{hm(pw.total.wall_s)}</div><div style={{width: 200, textAlign: 'right'}}>{kwh(pw.total.wh)}</div></div>
        <div style={{fontFamily: HEAD, fontWeight: 700, fontSize: 56, lineHeight: 1.1, marginTop: 30, color: C.cream,
          opacity: ease(local, 30, 44)}}>{c.headline}</div>
        <div style={{fontFamily: TYPE, fontSize: 19, lineHeight: 1.35, color: C.buff, marginTop: 16}}>{c.note}</div>
      </>)}
      {c.part === 'disclosure' && (<>
        <H1 size={48}>{c.title}</H1>
        <div style={{display: 'flex', gap: 40}}>
          <div style={{fontFamily: TYPE, fontSize: 25, lineHeight: 1.4, width: 880}}>
            {c.lines.map((l, i) => <div key={i} style={{marginTop: i ? 16 : 0, opacity: inAt(i, 8)}}>{l}</div>)}
          </div>
          <div style={{width: 320, height: 620, overflow: 'hidden', border: `3px solid ${C.cream}`, flexShrink: 0}}>
            <Img src={staticFile('gen/review_act2a.png')} style={{width: review.width * 0.36, maxWidth: 'none', marginLeft: -COL_X * 0.36}} />
          </div>
        </div></>)}
      {c.part === 'sources' && (<>
        <H1>{c.title}</H1>
        <div style={{columnCount: 2, columnGap: 50, fontFamily: TYPE, fontSize: 22, lineHeight: 1.38}}>
          {c.lines.map((l, i) => (
            <div key={i} style={{breakInside: 'avoid', marginBottom: 12, opacity: inAt(i, 2)}}>
              <span style={{fontWeight: 700}}>{l.claim}:</span> {l.source}{l.status === 'sourced' ? '' : ' (LINK TO COME)'}</div>))}
        </div>
        <div style={{position: 'absolute', left: 100, right: 100, bottom: 64, fontFamily: TYPE, fontSize: 22, lineHeight: 1.4, color: C.buff}}>{c.footer}</div>
      </>)}
      {c.part === 'credits' && (<>
        <div style={{fontFamily: TYPE, fontSize: 26, color: C.buff, letterSpacing: '0.08em'}}>{c.label.toUpperCase()}</div>
        <div style={{fontFamily: HEAD, fontWeight: 700, fontSize: 76, letterSpacing: '0.04em', marginBottom: 20}}>{c.title.toUpperCase()}</div>
        <div style={{display: 'grid', gridTemplateColumns: '440px 1fr', columnGap: 30, rowGap: 9, fontFamily: TYPE, fontSize: 22, lineHeight: 1.3}}>
          {c.lines.flatMap(([a, b], i) => [
            <div key={`a${i}`} style={{textAlign: 'right', color: C.buff, opacity: inAt(i, 2)}}>{a}</div>,
            <div key={`b${i}`} style={{opacity: inAt(i, 2), textWrap: 'pretty'}}>{b}</div>])}   {/* no one-word last line (production log 155) */}
        </div>
      </>)}
      {c.part === 'title' && (
        <AbsoluteFill style={{alignItems: 'center', justifyContent: 'center', flexDirection: 'column'}}>
          <div style={{fontFamily: HEAD, fontWeight: 700, fontSize: 110, letterSpacing: '0.06em', opacity: ease(local, 0, 10)}}>{c.title}</div>
          {(c.socials || []).map((x, i) => (   // the series' socials (production log 157)
            <div key={x} style={{fontFamily: TYPE, fontSize: 34, color: C.buff, marginTop: i ? 8 : 36, opacity: ease(local, 6 + 4 * i, 16 + 4 * i)}}>{x}</div>))}
        </AbsoluteFill>)}
    </AbsoluteFill>
  );
};
