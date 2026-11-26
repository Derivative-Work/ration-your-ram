import {loadFont as loadOswald} from '@remotion/google-fonts/Oswald';
import {loadFont as loadCourier} from '@remotion/google-fonts/CourierPrime';

// The brief's visual system: cream, black, ration-book buff and a single red; a condensed poster sans for headlines and
// a typewriter face for data. Technicolor (S28-S32) is the same palette, warmer.
export const {fontFamily: HEAD} = loadOswald('normal', {weights: ['500', '700'], subsets: ['latin']});
export const {fontFamily: TYPE} = loadCourier('normal', {weights: ['400', '700'], subsets: ['latin']});
export const C = {cream: '#f3ead3', paper: '#fbf6e8', ink: '#1d1a14', buff: '#d8c39a', red: '#b3261e', muted: '#6b6250'};
export const T = {cream: '#f6e3c4', paper: '#fbeed8', ink: '#22160e', buff: '#e0b878', red: '#c0392b', teal: '#2f6f6a'};
export const money = (v, d = 2) => '$' + Number(v).toLocaleString('en-US', {minimumFractionDigits: d, maximumFractionDigits: d});
export const Halftone = ({color = 'rgba(0,0,0,0.10)', size = 14}) => (
  <div style={{position: 'absolute', inset: 0, backgroundImage: `radial-gradient(${color} 22%, transparent 24%)`,
    backgroundSize: `${size}px ${size}px`}} />
);
