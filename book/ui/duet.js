/* Let the visitor hear the same four intervals 160 seconds apart. */
(() => {
  'use strict';
  const {roll, samples, attacks}=window.summerAnswer;
  const sound=window.summerSound;
  const buttons=[...document.querySelectorAll('[data-duet]')];
  const lights=[...document.querySelectorAll('.drops span')];
  const note=document.getElementById('duet-state');
  let active, recording, voices=[], work=0, animation;
  const stop=() => {
    work++;
    cancelAnimationFrame(animation);
    voices.forEach(v=>{v.stop();v.disconnect();});
    voices=[];
    sound.unload(recording);
    recording=null;
    active=null;
    buttons.forEach(b=>b.setAttribute('aria-pressed','false'));
    lights.forEach(l=>l.classList.remove('strike'));
    note.textContent='';
  };
  function follow(now,position) {
    note.textContent='G   ·   F   ·   E♭   ·   D';
    const update=()=>{
      if (now!==work) return;
      const t=position();
      lights.forEach((l,i)=>l.classList.toggle('strike', t>=attacks[i] && t<attacks[i]+.48));
      if (t>=samples/48000) stop();
      else animation=requestAnimationFrame(update);
    };
    update();
  }
  async function play(button) {
    const wasPlaying=active===button;
    stop();
    if (wasPlaying) return;
    const now=work;
    const mode=button.dataset.duet;
    active=button;
    button.setAttribute('aria-pressed','true');
    note.textContent='Loading the two phrases…';
    try {
      if(!sound.hasMixer){
        const track=sound.recording(mode==='strings'?'opening':mode);
        recording=track;
        track.onended=()=>{if(now===work)stop();};
        await track.play();
        if(now===work) follow(now,()=>track.currentTime);
        return;
      }
      const ctx=sound.audio();
      await ctx.resume();
      const tracks=await sound.pair(roll,samples);
      if (now!==work) return;
      const start=ctx.currentTime+.035, duration=samples/48000;
      tracks.forEach((buffer,i)=>{
        if ((!i && mode==='china') || (i && mode==='strings')) return;
        const gain=ctx.createGain(), value=i?6:.65;
        gain.gain.setValueAtTime(0,start);
        gain.gain.linearRampToValueAtTime(value,start+.015);
        gain.gain.setValueAtTime(value,start+duration-.23);
        gain.gain.linearRampToValueAtTime(0,start+duration);
        const voice=ctx.createBufferSource();
        voice.buffer=buffer;
        voice.connect(gain).connect(ctx.destination);
        voice.start(start);
        voices.push(voice);
      });
      follow(now,()=>ctx.currentTime-start);
    } catch {
      if (now===work) {
        stop();
        note.textContent='The audio could not be opened. Try a browser with FLAC playback.';
      }
    }
  }
  stop();
  buttons.forEach(b=>b.onclick=()=>play(b));
  window.addEventListener('pagehide',stop);
  document.addEventListener('summer:quiet',stop);
})();
