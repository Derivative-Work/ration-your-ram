import {createContext, useContext} from 'react';
import {useVideoConfig} from 'remotion';

// A scene's own length in frames. Inside the animatic's shot Sequences, Remotion's useVideoConfig() returns the whole
// composition's duration (checked: 5242 at S10), so every shot provides its length here and scenes read it.
export const ShotDuration = createContext(null);
export const useShotDuration = () => {
  const d = useContext(ShotDuration);
  const {durationInFrames} = useVideoConfig();
  return d ?? durationInFrames;
};
