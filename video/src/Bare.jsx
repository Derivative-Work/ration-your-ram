import {createContext, useContext} from 'react';

// What a composition built on the animatic leaves out (production log 162). The animatic shows everything. The Short
// (and the final master, later) render the same frames without the working labels (shot tags, "real terminal · path"
// lines, the timeline strip), and the Short draws its own captions, stamps and audio in its 9:16 frame.
export const Bare = createContext({labels: true, strip: true, captions: true, stamps: true, audio: true});
export const useShow = (what) => useContext(Bare)[what] !== false;
