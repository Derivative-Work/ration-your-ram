import {Composition} from 'remotion';
import {Animatic} from './Animatic.jsx';
import timeline from './data/timeline.json';
import {PROPS} from './props/Props.jsx';
import {Short} from './Short.jsx';
import {Master} from './Master.jsx';
import {THUMBS} from './Thumbnail.jsx';
import shorts from './data/shorts.json';

// The animatic: every shot of the brief as a card at its timing-map position, with the real audio and captions.
// Real footage and the G scenes replace the cards as they arrive (production log 64).
// The printable props (src/props/Props.jsx) are one-frame stills at 300 dpi.
export const Root = () => (
  <>
    <Composition id="Animatic" component={Animatic} durationInFrames={timeline.duration_frames}
      fps={timeline.fps} width={timeline.width} height={timeline.height} defaultProps={{timeline}} />
    {/* the master for upload: the animatic without its working labels and strip (production log 163) */}
    <Composition id="Master" component={Master} durationInFrames={timeline.duration_frames}
      fps={timeline.fps} width={timeline.width} height={timeline.height} defaultProps={{timeline}} />
    {/* thumbnail options for upload, 1280 x 720 (production log 166) */}
    {Object.entries(THUMBS).map(([k, T]) => (
      <Composition key={k} id={`Thumb-${k}`} component={T} durationInFrames={timeline.duration_frames} fps={24} width={1280} height={720} />))}
    {/* the Shorts, 9:16 (config/shorts.json; production log 162, 166) */}
    {shorts.shorts.map((sh) => (
      <Composition key={sh.id} id={`Short-${sh.id}`} component={Short} durationInFrames={sh.frames} fps={shorts.fps}
        width={shorts.width} height={shorts.height} defaultProps={{id: sh.id}} />))}
    {PROPS.map((p) => <Composition key={p.id} id={p.id} component={p.component} defaultProps={p.props || {}} durationInFrames={p.frames || 1} fps={24} width={p.width} height={p.height} />)}
  </>
);
