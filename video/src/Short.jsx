import {AbsoluteFill, Audio, Sequence, staticFile, useCurrentFrame} from 'remotion';
import {Animatic, RenderStamp} from './Animatic.jsx';
import {Bare} from './Bare.jsx';
import data from './data/shorts.json';
import timeline from './data/timeline.json';
import {C, TYPE} from './theme.js';

// A Short (config/shorts.json, built by scripts/build_short.py; production log 162, two Shorts since 166): the animatic's own frames,
// without its labels, captions, stamps or audio, placed in a 1080 x 1920 frame shot by shot. 'crop' fills the height
// with the 4:3 frame's point cx at the centre; 'fit' shows the whole 4:3 frame on the backdrop. Its own captions (the
// sung lines, above the Shorts player's bottom bar), the RENDERED LOCALLY stamp on the R shots, and the spliced mix.
const BARE = {labels: false, strip: false, captions: false, stamps: false, audio: false};
const W4 = 1440, H4 = 1080;

const framingAt = (short, f) => {
  let cur = short.framing[0];
  for (const x of short.framing) { if (x.out <= f) cur = x; else break; }
  return cur;
};
const place = (fr) => {
  if (fr.mode === 'crop') {
    const s = data.height / H4;
    return {s, x: data.width / 2 - fr.cx * s, y: 0};
  }
  const s = fr.scale ?? data.frame.fit_scale, cx = fr.cx ?? W4 / 2;
  return {s, x: data.width / 2 - cx * s, y: data.frame.fit_cy - (H4 / 2) * s};
};

const Caption = ({text}) => {
  const c = data.caption_style;
  return (
    <div style={{position: 'absolute', left: c.left, width: c.width, bottom: c.bottom, display: 'flex', justifyContent: 'center'}}>
      <div style={{background: C.ink, color: C.cream, fontFamily: TYPE, fontSize: c.font_px, lineHeight: 1.25,
        padding: '10px 22px', textAlign: 'center'}}>{text}</div>
    </div>
  );
};

export const shortById = (id) => data.shorts.find((x) => x.id === id);
export const Short = ({id}) => {
  const short = shortById(id);
  const f = useCurrentFrame();
  const fr = framingAt(short, f);
  const {s, x, y} = place(fr);
  const st = data.stamp;
  return (
    <AbsoluteFill style={{background: data.frame.backdrop}}>
      <div style={{position: 'absolute', left: x, top: y, width: W4, height: H4, transformOrigin: '0 0', transform: `scale(${s})`}}>
        <Bare.Provider value={BARE}>
          {short.segments.map((g, i) => (
            <Sequence key={i} from={g.out} durationInFrames={g.frames} name={`segment ${i + 1}: master ${g.from_frame}`}>
              <Sequence from={-g.from_frame} name="the animatic">
                <Animatic timeline={timeline} />
              </Sequence>
            </Sequence>))}
        </Bare.Provider>
      </div>
      {fr.stamp && (
        <div style={{position: 'absolute', left: data.width - W4 * st.scale, top: st.top, width: W4, height: H4,
          transformOrigin: '0 0', transform: `scale(${st.scale})`}}>
          <AbsoluteFill><RenderStamp /></AbsoluteFill>
        </div>)}
      {short.captions.map((c, i) => (
        <Sequence key={`c${i}`} from={c.from} durationInFrames={Math.max(1, c.to - c.from)} name="caption">
          <Caption text={c.text} />
        </Sequence>))}
      <Audio src={staticFile(short.audio)} />
    </AbsoluteFill>
  );
};
