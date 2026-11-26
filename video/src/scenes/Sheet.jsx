import {loadFont as loadMusic} from '@remotion/google-fonts/NotoMusic';

// A small engraver for one voice of YuE2's ABC, drawn as SVG: treble staff, note heads, stems, beams by the beat, dots,
// ties, accidentals, rests and chord symbols. Written for S27c (production log 72) instead of abcjs, which the session's
// permission classifier didn't allow in the video project. The notes are the real score's; only the drawing is ours.
//
// YuE2's ABC dialect carries an accidental to the same letter in every octave for the rest of the bar (see
// review/index.html displayAbc); standard notation carries it on the same line or space only, so an accidental is
// drawn wherever the pitch differs from what the staff position already shows in that bar.

export const {fontFamily: MUSIC} = loadMusic('normal', {subsets: ['latin', 'music']});

const GLYPH = {clef: '\u{1D11E}', sharp: '\u266F', flat: '\u266D', natural: '\u266E',
  rest16: '\u{1D13B}', rest8: '\u{1D13C}', rest4: '\u{1D13D}', rest2: '\u{1D13E}', rest1: '\u{1D13F}'};

// One voice's bars, with the comment ("% verse") each bar sits under.
export const voiceBars = (abc, voice) => {
  let v = null, sec = null;
  const bars = [];
  for (const line of abc.split('\n')) {
    if (line.startsWith('%')) { sec = line.slice(1).trim(); continue; }
    const m = /^V:\s*(\S+)/.exec(line);
    if (m) { v = m[1]; continue; }
    if (v !== voice || /^[A-Za-z]:/.test(line)) continue;
    for (const b of line.split('|')) if (b.trim()) bars.push({section: sec, text: b});
  }
  return bars;
};

export const header = (abc, key) => (new RegExp(`^${key}:\\s*(.*)$`, 'm').exec(abc) || [])[1]?.trim();

const LETTERS = 'CDEFGAB';
const ACC = {'^': 1, '^^': 2, '_': -1, '__': -2, '=': 0};

// Tokens of one bar: notes {step (diatonic, C4 = 28), alter, dur, tie, chord, onset} and rests {rest, dur, onset}.
export const parseBar = (text, barUnits) => {
  const out = [];
  let i = 0, onset = 0, chord = null;
  const carried = {};   // YuE2: by letter, every octave
  while (i < text.length) {
    const c = text[i];
    if (c === '"') { const j = text.indexOf('"', i + 1); chord = text.slice(i + 1, j); i = j + 1; continue; }
    if (c === '-') { if (out.length) out[out.length - 1].tie = true; i++; continue; }
    if (c === 'Z') { out.push({rest: true, whole: true, dur: barUnits, onset: 0, chord}); chord = null; i++; onset = barUnits; continue; }
    const m = /^(\^\^|__|\^|_|=)?([A-Ga-gz])([',]*)(\d*)(\/?)(\d*)/.exec(text.slice(i));
    if (!m) { i++; continue; }
    let dur = m[4] ? parseInt(m[4], 10) : 1;
    if (m[5]) dur = dur / (m[6] ? parseInt(m[6], 10) : 2);
    if (m[2] === 'z') {
      out.push({rest: true, dur, onset, chord});
    } else {
      const L = m[2].toUpperCase();
      let oct = m[2] === L ? 4 : 5;
      for (const ch of m[3]) oct += ch === "'" ? 1 : -1;
      if (m[1]) carried[L] = ACC[m[1]];
      out.push({step: oct * 7 + LETTERS.indexOf(L), alter: carried[L] ?? 0, dur, onset, chord});
    }
    chord = null;
    onset += dur;
    i += m[0].length;
  }
  return out;
};

// Draw systems of bars. Returns an <svg>. Units: the staff space is `sp` px.
export const Staff = ({bars, width, perSystem = 4, sp = 16, meter = '2/4', unit = 16, ink = '#1d1a14', chordFont}) => {
  const [num, den] = meter.split('/').map(Number);
  const barUnits = (num / den) * unit;
  const beatUnits = unit / den;
  const parsed = bars.map((b) => parseBar(b.text, barUnits));
  const systems = [];
  for (let s = 0; s < parsed.length; s += perSystem) systems.push(parsed.slice(s, s + perSystem));
  const sysH = sp * 13;
  const top = sp * 4.5;
  const height = systems.length * sysH + sp * 2;
  const els = [];
  const tieFrom = [];   // ties carry across bars and systems: [x, y, stemUp]
  systems.forEach((sys, si) => {
    const y0 = top + si * sysH;           // top staff line
    const yOf = (step) => y0 + 4 * sp - (step - 30) * (sp / 2);   // E4 (30) is the bottom line
    const lead = si === 0 ? sp * 7.5 : sp * 4.2;
    for (let l = 0; l < 5; l++) els.push(<line key={`l${si}${l}`} x1={0} x2={width} y1={y0 + l * sp} y2={y0 + l * sp} stroke={ink} strokeWidth={1.3} />);
    els.push(<text key={`c${si}`} x={sp * 0.2} y={y0 + 3 * sp} fontFamily={MUSIC} fontSize={sp * 4} fill={ink}>{GLYPH.clef}</text>);
    if (si === 0) {
      els.push(<text key="tn" x={sp * 4.4} y={y0 + 2 * sp} fontFamily="serif" fontWeight={700} fontSize={sp * 2.3} fill={ink} textAnchor="middle">{num}</text>);
      els.push(<text key="td" x={sp * 4.4} y={y0 + 4 * sp} fontFamily="serif" fontWeight={700} fontSize={sp * 2.3} fill={ink} textAnchor="middle">{den}</text>);
    }
    const bw = (width - lead) / perSystem;
    sys.forEach((toks, bi) => {
      const bx = lead + bi * bw;
      const xOf = (onset) => bx + sp * 1.4 + (onset / barUnits) * (bw - sp * 2.4);
      els.push(<line key={`b${si}${bi}`} x1={bx + bw} x2={bx + bw} y1={y0} y2={y0 + 4 * sp} stroke={ink} strokeWidth={1.6} />);
      const shown = {};   // what each staff position shows in this bar
      const notes = [];
      toks.forEach((t, ti) => {
        const x = t.whole ? bx + bw / 2 : xOf(t.onset);
        if (t.chord) els.push(<text key={`h${si}${bi}${ti}`} x={x - sp * 0.5} y={y0 - sp * 1.6} fontFamily={chordFont} fontWeight={700} fontSize={sp * 1.35} fill={ink}>{t.chord}</text>);
        if (t.rest) {
          const g = t.whole ? GLYPH.rest16 : GLYPH[`rest${Math.min(16, t.dur >= 8 ? 8 : t.dur >= 4 ? 4 : t.dur >= 2 ? 2 : 1)}`];
          const ry = t.whole ? y0 + sp : t.dur >= 8 ? y0 + 2 * sp : y0 + 2 * sp;
          els.push(<text key={`r${si}${bi}${ti}`} x={x} y={ry} fontFamily={MUSIC} fontSize={sp * 4} fill={ink} textAnchor="middle">{g}</text>);
          if (t.dur === 3 || t.dur === 6) els.push(<circle key={`rd${si}${bi}${ti}`} cx={x + sp * 1.1} cy={y0 + 1.5 * sp} r={sp * 0.2} fill={ink} />);
          return;
        }
        const y = yOf(t.step);
        // Ledger lines.
        for (let s = 28; s >= t.step; s -= 2) els.push(<line key={`ll${si}${bi}${ti}${s}`} x1={x - sp * 0.9} x2={x + sp * 0.9} y1={yOf(s)} y2={yOf(s)} stroke={ink} strokeWidth={1.3} />);
        for (let s = 40; s <= t.step; s += 2) els.push(<line key={`lu${si}${bi}${ti}${s}`} x1={x - sp * 0.9} x2={x + sp * 0.9} y1={yOf(s)} y2={yOf(s)} stroke={ink} strokeWidth={1.3} />);
        if ((shown[t.step] ?? 0) !== t.alter) {
          const g = t.alter > 0 ? GLYPH.sharp : t.alter < 0 ? GLYPH.flat : GLYPH.natural;
          els.push(<text key={`a${si}${bi}${ti}`} x={x - sp * 1.05} y={y + sp * 0.45} fontFamily={MUSIC} fontSize={sp * 2.2} fill={ink} textAnchor="end">{g}</text>);
          shown[t.step] = t.alter;
        }
        const hollow = t.dur >= 8;
        els.push(<ellipse key={`n${si}${bi}${ti}`} cx={x} cy={y} rx={sp * 0.66} ry={sp * 0.46} transform={`rotate(-20 ${x} ${y})`}
          fill={hollow ? 'none' : ink} stroke={ink} strokeWidth={hollow ? 2.2 : 1} />);
        if (t.dur === 3 || t.dur === 6 || t.dur === 12) els.push(<circle key={`d${si}${bi}${ti}`} cx={x + sp * 1.1} cy={y - ((t.step % 2 === 0) ? sp * 0.5 : 0)} r={sp * 0.2} fill={ink} />);
        notes.push({...t, x, y, beat: Math.floor(t.onset / beatUnits)});
        if (tieFrom.length) {
          const [tx, ty] = tieFrom.pop();
          const from = tx > x ? lead - sp : tx;   // a tie over a system break starts at the line's head
          els.push(<path key={`t${si}${bi}${ti}`} d={`M ${from + sp * 0.6} ${ty + sp * 0.7} Q ${(from + x) / 2} ${ty + sp * 1.8} ${x - sp * 0.6} ${y + sp * 0.7}`} fill="none" stroke={ink} strokeWidth={1.6} />);
        }
        if (t.tie) tieFrom.push([x, y]);
      });
      // Stems, flags and beams: notes shorter than a beat that start in the same beat share a beam.
      const groups = [];
      for (const n of notes) {
        const g = groups[groups.length - 1];
        if (n.dur < beatUnits && g && g[0].dur < beatUnits && g[0].beat === n.beat) g.push(n); else groups.push([n]);
      }
      groups.forEach((g, gi) => {
        if (g[0].dur >= 16) return;
        const avg = g.reduce((a, n) => a + n.step, 0) / g.length;
        const up = avg < 34;
        const len = sp * 3.4;
        const sx = (n) => n.x + (up ? sp * 0.6 : -sp * 0.6);
        const tipY = up ? Math.min(...g.map((n) => n.y)) - len : Math.max(...g.map((n) => n.y)) + len;
        g.forEach((n, ni) => els.push(<line key={`s${si}${bi}${gi}${ni}`} x1={sx(n)} x2={sx(n)} y1={n.y} y2={g.length > 1 ? tipY : n.y + (up ? -len : len)} stroke={ink} strokeWidth={1.5} />));
        if (g.length > 1) {
          const bt = sp * 0.5;
          els.push(<rect key={`bm${si}${bi}${gi}`} x={sx(g[0])} y={up ? tipY : tipY - bt} width={sx(g[g.length - 1]) - sx(g[0]) + 1.5} height={bt} fill={ink} />);
          g.forEach((n, ni) => {
            if (n.dur > 1) return;   // sixteenths: a second beam, to the neighbour (or a stub)
            const nb = g[ni + 1]?.dur === 1 ? g[ni + 1] : null;
            const x1 = sx(n), x2 = nb ? sx(nb) : x1 + (ni === g.length - 1 ? -sp : sp);
            const y2 = up ? tipY + bt * 1.8 : tipY - bt * 2.8;
            els.push(<rect key={`b2${si}${bi}${gi}${ni}`} x={Math.min(x1, x2)} y={y2} width={Math.abs(x2 - x1) + 1.5} height={bt} fill={ink} />);
          });
        } else if (g[0].dur < beatUnits) {
          const n = g[0], fy = n.y + (up ? -len : len);
          const flags = n.dur <= 1 ? 2 : 1;
          for (let k = 0; k < flags; k++) {
            const yy = fy + (up ? k * sp * 0.9 : -k * sp * 0.9);
            els.push(<path key={`f${si}${bi}${gi}${k}`} d={`M ${sx(n)} ${yy} q ${sp * 1.2} ${up ? sp * 1.1 : -sp * 1.1} ${sp * 0.9} ${up ? sp * 2.6 : -sp * 2.6}`} fill="none" stroke={ink} strokeWidth={2.2} />);
          }
        }
      });
    });
  });
  return <svg width={width} height={height} viewBox={`0 0 ${width} ${height}`}>{els}</svg>;
};
