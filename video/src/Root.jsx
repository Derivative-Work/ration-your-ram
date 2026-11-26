import {Composition} from 'remotion';
import {Animatic} from './Animatic.jsx';
import timeline from './data/timeline.json';

// The animatic: every shot of the brief as a card at its timing-map position, with the real audio and captions.
// Real footage and the G scenes replace the cards as they arrive (production log 64).
export const Root = () => (
  <Composition id="Animatic" component={Animatic} durationInFrames={timeline.duration_frames}
    fps={timeline.fps} width={timeline.width} height={timeline.height} defaultProps={{timeline}} />
);
