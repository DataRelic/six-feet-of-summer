/* Each stereo pair belongs to the same interval of the 48 kHz master. */
(() => {
  'use strict';
  const cache = new Map();
  const local = new Map();
  let context;
  function audio() {
    if (!context) context = new AudioContext({sampleRate:48000, latencyHint:'interactive'});
    return context;
  }
  function onDisk(i, path) {
    return new Promise((resolve, reject) => {
      const el = document.createElement('script');
      const finish = (fn, value) => {
        el.remove();
        local.delete(i);
        fn(value);
      };
      local.set(i, tracks => {
        try {
          finish(resolve, tracks.map(t => Uint8Array.from(atob(t), c => c.charCodeAt(0)).buffer));
        } catch (err) { finish(reject, err); }
      });
      el.src = path+'.js';
      el.onerror = el.onload = () => {
        if (local.has(i)) finish(reject, new Error('The audio file is missing or damaged.'));
      };
      document.head.append(el);
    });
  }
  window.summerReel = (i, tracks) => local.get(i)?.(tracks);
  async function load(i, samples) {
    const path = '../reels/'+String(i).padStart(2,'0');
    const bytes = !document.body.hasAttribute('data-stream') ? await onDisk(i,path) :
      await Promise.all([0,1].map(async j => {
        const response = await fetch(path+'-'+j+'.flac');
        if (!response.ok) throw new Error('Could not read this passage.');
        return response.arrayBuffer();
      }));
    const buffers = await Promise.all(bytes.map(b => audio().decodeAudioData(b)));
    if (buffers.length !== 2 || buffers.some(b => b.numberOfChannels !== 2 ||
        b.sampleRate !== 48000 || b.length !== samples)) {
      throw new Error('The tracks do not match the performance clock.');
    }
    return buffers;
  }
  function pair(i,samples) {
    if (!cache.has(i)) {
      const item = load(i,samples).catch(err => {cache.delete(i); throw err;});
      cache.set(i,item);
      // Never discard an unfinished local script. Its callback is addressed by roll number.
      item.then(() => {
        for (const key of cache.keys()) {
          if (cache.size <= 3) break;
          if (key !== i && !local.has(key)) cache.delete(key);
        }
      }, () => {});
    }
    return cache.get(i);
  }
  // Standalone AAC masters also let a browser without a Web Audio mixer audition each mix.
  function recording(key) {
    const sound = new Audio();
    sound.preload = 'auto';
    sound.src = '../audio/'+key+'.m4a';
    return sound;
  }
  function unload(sound) {
    if (!sound) return;
    sound.pause();
    sound.removeAttribute('src');
    sound.load();
  }
  window.summerSound = {audio,pair,recording,unload,hasMixer:typeof AudioContext==='function'};
})();
