import {Composition} from 'remotion';
import {Animatic} from './Animatic.jsx';
import timeline from './data/timeline.json';
import {PROPS} from './props/Props.jsx';
import {Short} from './Short.jsx';
import {Master} from './Master.jsx';
import short from './data/short.json';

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
    {/* the Short, 9:16 (config/short.json; production log 162) */}
    <Composition id="Short" component={Short} durationInFrames={short.frames} fps={short.fps} width={short.width} height={short.height} />
    {PROPS.map((p) => <Composition key={p.id} id={p.id} component={p.component} defaultProps={p.props || {}} durationInFrames={p.frames || 1} fps={24} width={p.width} height={p.height} />)}
  </>
);
