import {AbsoluteFill, Audio, Img, Sequence, interpolate, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {ShotDuration, useShotDuration} from '../shot.js';
import {C, HEAD, Halftone, TYPE} from '../theme.js';
import {CabinetMonitor, castAt} from '../Monitor.jsx';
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
const Label = ({children, dark = true}) => (
  <div style={{position: 'absolute', left: 30, top: 52, fontFamily: TYPE, fontSize: 20, color: dark ? C.cream : C.ink}}>{children}</div>
);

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
      <div style={{position: 'absolute', left: 36, top: 96}}>
        <CabinetMonitor asset={CABINETS.old_box} text={castAt(castS10, t, 34)} height={640} cols={72} worn />
        <div style={{width: 590, marginTop: 12, fontFamily: TYPE, fontSize: 30, color: C.ink, background: C.cream,
          border: `4px solid ${C.ink}`, padding: '6px 14px', opacity: ease(f, d * 0.3, d * 0.34), fontVariantNumeric: 'tabular-nums'}}>
          no new output for {clock(quiet)}</div>
      </div>
      <div style={{position: 'absolute', left: 700, top: 170, width: 1440, height: 1080, transform: 'scale(0.6)', transformOrigin: '0 0'}}>
        <Thermometer />
      </div>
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

// ---- END: the end card, in the brief's order: the logs scrolling as typewriter text, the totals, the disclosure,
// the sources, the series title: Derivative Work (user, Nov 27: "Series title is Derivative Work"; production log 139); the optional quote
// (item 5) waits on the user and isn't shown.
const PARTS = [['logs', 0, 0.27], ['totals', 0.27, 0.5], ['disclosure', 0.5, 0.77], ['sources', 0.77, 0.92], ['title', 0.92, 1]];
const wh = (v) => `${v.toLocaleString('en-US', {maximumFractionDigits: 1})} Wh`;
export const EndCard = () => {
  const f = useCurrentFrame();
  const d = useShotDuration();
  const e = facts.endcard;
  const part = PARTS.find(([, a, b]) => f >= a * d && f < b * d) || PARTS[PARTS.length - 1];
  const local = f - part[1] * d, len = (part[2] - part[1]) * d;
  const H1 = ({children}) => <div style={{fontFamily: HEAD, fontWeight: 700, fontSize: 64, letterSpacing: '0.05em', marginBottom: 22}}>{children}</div>;
  const Row = ({a, b, c}) => (
    <div style={{display: 'flex', fontFamily: TYPE, fontSize: 30, padding: '12px 0', borderBottom: `2px dashed ${C.buff}`}}>
      <div style={{width: 720}}>{a}</div><div style={{width: 230}}>{b}</div><div style={{width: 310, textAlign: 'right'}}>{c}</div></div>
  );
  const runs = (r) => `${r.runs} run${r.runs === 1 ? '' : 's'}${r.failed ? `, ${r.failed} failed` : ''}`;
  return (
    <AbsoluteFill style={{background: C.ink, color: C.cream, padding: '70px 90px', filter: 'grayscale(1)'}}>
      {part[0] === 'logs' && (<>
        <H1>FROM THE LOGS · {e.log_titles.length} ENTRIES</H1>
        <div style={{position: 'absolute', left: 90, right: 90, top: 190, bottom: 170, overflow: 'hidden'}}>
          <div style={{fontFamily: TYPE, fontSize: 26, lineHeight: 1.45, transform: `translateY(${-ease(local, 0, len) * (e.log_titles.length * 37.7 - 600)}px)`}}>
            {e.log_titles.map((t, i) => <div key={i} style={{whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis'}}>{t}</div>)}
          </div>
        </div></>)}
      {part[0] === 'totals' && (<>
        <H1>TOTALS</H1>
        <Row a="WHAT" b="RUNS" c="TIME · GPU" />
        <Row a={e.old_box.what} b={runs(e.old_box)} c={`${clock(e.old_box.wall_s)} · ${wh(e.old_box.gpu_wh)}`} />
        <Row a={e.yue2.what} b={runs(e.yue2)} c={`${clock(e.yue2.wall_s)} · ${wh(e.yue2.gpu_wh)}`} />
        <Row a={e.announcer.what} b={runs(e.announcer)} c={`${clock(e.announcer.wall_s)} · ${wh(e.announcer.gpu_wh)}`} />
        <Row a={`RTX 5090 · ACE-Step, Act 2a: ${e.act2a.takes} takes, ${e.act2a.chosen || 'none'} chosen`} b={`${e.act2a.batches} batches`}
          c={`${wh(e.act2a.gpu_wh_generate)} generating`} />
        <div style={{fontFamily: TYPE, fontSize: 22, color: C.buff, marginTop: 18}}>Wall-clock time per run; GPU energy from nvidia-smi over each run (Act 2a: during generation).</div>
      </>)}
      {part[0] === 'disclosure' && (<>
        <H1>SONG AND NEWSREEL GENERATED LOCALLY; EVERYTHING ELSE IS REAL.</H1>
        <div style={{display: 'flex', gap: 44}}>
          <div style={{fontFamily: TYPE, fontSize: 29, lineHeight: 1.45, width: 760}}>
            <div>Generation driven by Claude Code; every take chosen by hand.</div>
            <div style={{marginTop: 14}}>New box: {e.counts.music_takes + e.counts.voice_takes} takes generated ({e.counts.music_takes} music, {e.counts.voice_takes} voice) and {e.counts.scores} scores ({e.counts.score_edits} of them edits, {e.counts.scores_approved} approved); {e.counts.chosen} takes chosen.</div>
            <div style={{marginTop: 14}}>The score was edited at the user's request: the song is version A of score 1.</div>
            <div style={{marginTop: 14}}>The announcer's voice is generated (Qwen3-TTS, a designed voice, no real person's).</div>
            <div style={{marginTop: 14}}>YuE2's license and its carve-out for generated content: see the sources.</div>
          </div>
          <div style={{width: 420, height: 560, overflow: 'hidden', border: `3px solid ${C.cream}`}}>
            <Img src={staticFile('gen/review_act2a.png')} style={{width: review.width * 0.45, maxWidth: 'none', marginLeft: -COL_X * 0.45}} />
          </div>
        </div></>)}
      {part[0] === 'sources' && (<>
        <H1>SOURCES</H1>
        <div style={{columnCount: 2, columnGap: 50, fontFamily: TYPE, fontSize: 22, lineHeight: 1.5}}>
          {e.claims.map((c, i) => <div key={i} style={{breakInside: 'avoid'}}>{c.what}: {c.status === 'sourced' ? 'in the sources file' : 'LINK TO COME'}</div>)}
          <div>Every price, date and claim, with links: the sources file{e.claims.some((c) => c.status !== 'sourced') ? ' (links to come)' : ''}.</div>
        </div></>)}
      {part[0] === 'title' && (
        <AbsoluteFill style={{alignItems: 'center', justifyContent: 'center'}}>
          <div style={{fontFamily: HEAD, fontWeight: 700, fontSize: 110, letterSpacing: '0.06em', opacity: ease(local, 0, 8)}}>DERIVATIVE WORK</div>
        </AbsoluteFill>)}
    </AbsoluteFill>
  );
};
