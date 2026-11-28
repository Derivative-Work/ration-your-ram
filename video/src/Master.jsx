import {Animatic} from './Animatic.jsx';
import {Bare} from './Bare.jsx';

// The master for upload (production log 163): the animatic without its working labels (shot tags, "real terminal ·
// path" lines) and the timeline strip. Everything else (stamps, burned captions, the audio) as in the animatic.
const MASTER = {labels: false, strip: false};
export const Master = ({timeline}) => (
  <Bare.Provider value={MASTER}><Animatic timeline={timeline} /></Bare.Provider>
);
