import {loadFont as loadOswald} from '@remotion/google-fonts/Oswald';
import {loadFont as loadCourier} from '@remotion/google-fonts/CourierPrime';

// The brief's visual system: cream, black, ration-book buff and a single red; a condensed poster sans for headlines and
// a typewriter face for data. Technicolor (S28-S32) is the same palette, warmer.
export const {fontFamily: HEAD} = loadOswald('normal', {weights: ['500', '700'], subsets: ['latin']});
export const {fontFamily: TYPE} = loadCourier('normal', {weights: ['400', '700'], subsets: ['latin']});
export const C = {cream: '#f3ead3', paper: '#fbf6e8', ink: '#1d1a14', buff: '#d8c39a', red: '#b3261e', muted: '#6b6250'};
export const T = {cream: '#f6e3c4', paper: '#fbeed8', ink: '#22160e', buff: '#e0b878', red: '#c0392b', teal: '#2f6f6a'};
export const money = (v, d = 2) => '$' + Number(v).toLocaleString('en-US', {minimumFractionDigits: d, maximumFractionDigits: d});
// The frame is the 4:3 picture itself, 1440 x 1080, with no pillarbox (user, Nov 27: "I want a 4:3 1080p video", so a
// taller screen shows it with no bars at all; production log 144). Until then the picture was pillarboxed in a 16:9
// frame. Stage is the 1440-wide box a card is laid out in; at 4:3 it is the whole frame (SX = 0).
export const W = 1440, H = 1080, SX = (W - 1440) / 2;
export const Stage = ({children, style}) => (
  <div style={{position: 'absolute', left: SX, top: 0, width: 1440, height: H, boxSizing: 'border-box', ...style}}>{children}</div>
);
export const Halftone = ({color = 'rgba(0,0,0,0.10)', size = 14}) => (
  <div style={{position: 'absolute', inset: 0, backgroundImage: `radial-gradient(${color} 22%, transparent 24%)`,
    backgroundSize: `${size}px ${size}px`}} />
);
